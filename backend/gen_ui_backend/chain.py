from typing import List, Optional
from typing_extensions import TypedDict

from langchain.output_parsers.openai_tools import JsonOutputToolsParser
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from typing import Any
from langchain_groq import ChatGroq

# from gen_ui_backend.tools.github import github_repo
from gen_ui_backend.tools.invoice import invoice_parser
# from gen_ui_backend.tools.weather import weather_data
from gen_ui_backend.tools.database import execute_query
from gen_ui_backend.tools.stocks import get_stocks_data
from dotenv import load_dotenv
import os

# Load environment variables from backend directory
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# Ensure GROQ_API_KEY is available
if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY environment variable is required. Please set it in your .env file.")


class GenerativeUIState(TypedDict, total=False):
    input: HumanMessage
    messages: Optional[List[HumanMessage]]  # For frontend compatibility
    result: Optional[str]
    """Plain text response if no tool was used."""
    tool_calls: Optional[List[dict]]
    """A list of parsed tool calls."""
    tool_result: Optional[dict]
    """The result of a tool call."""


def process_input(state: GenerativeUIState) -> GenerativeUIState:
    """Process input from frontend format to internal format."""
    # If we have input as a list (from frontend), convert to proper format
    if "input" in state and isinstance(state["input"], list):
        messages = state["input"]
        if len(messages) > 0:
            # Convert all messages to HumanMessage objects
            processed_messages = []
            for msg in messages:
                if isinstance(msg, dict) and "content" in msg:
                    processed_messages.append(HumanMessage(content=msg["content"]))
                elif isinstance(msg, str):
                    processed_messages.append(HumanMessage(content=msg))
                elif isinstance(msg, HumanMessage):
                    processed_messages.append(msg)
            state["input"] = processed_messages
    # If we have messages (alternative field), convert to proper format
    elif "messages" in state and state["messages"]:
        messages = state["messages"]
        if isinstance(messages, list) and len(messages) > 0:
            # Convert all messages to HumanMessage objects
            processed_messages = []
            for msg in messages:
                if isinstance(msg, dict) and "content" in msg:
                    processed_messages.append(HumanMessage(content=msg["content"]))
                elif isinstance(msg, str):
                    processed_messages.append(HumanMessage(content=msg))
                elif isinstance(msg, HumanMessage):
                    processed_messages.append(msg)
            state["input"] = processed_messages
    # If we already have input as HumanMessage, wrap it in a list
    elif "input" in state and isinstance(state["input"], HumanMessage):
        state["input"] = [state["input"]]
    elif "input" not in state:
        raise ValueError("No input or messages provided")
    
    return state


def invoke_model(state: GenerativeUIState, config: RunnableConfig) -> GenerativeUIState:
    tools_parser = JsonOutputToolsParser()
    initial_prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a helpful assistant. You have access to tools for specific tasks:\n"
                + "- execute_query: For executing SQL queries on the database\n"
                + "- invoice-parser: For parsing invoice data\n"
                + "- get_stocks_data: For getting stock market data\n\n"
                + "ONLY use tools when the user specifically asks for:\n"
                + "- Database queries (customers and employees tables)\n"
                + "  customers(id, name, email, age, city)\n"
                + "  employees(id, name, department, salary)\n"
                + "- Invoice parsing\n"
                + "- Stock market data (use get_stocks_data with specific company names like 'Apple', 'Tesla', 'Microsoft' or categories like 'popular', 'tech', 'finance', 'all')\n"
                + "For all other questions (greetings, math, general conversation, etc.), respond with plain text without using any tools.",
            ),
            MessagesPlaceholder("input"),
        ]
    )
    # Use Groq model - you can change the model here
    # Available models: 'llama-3.1-8b-instant', 'mixtral-8x7b-32768', 'gemma2-9b-it'
    model = ChatGroq(
        model='llama-3.1-8b-instant',  # Fast and reliable model
        temperature=0,
        groq_api_key=os.getenv("GROQ_API_KEY")
    )
    tools = [invoice_parser, execute_query, get_stocks_data]
    model_with_tools = model.bind_tools(tools)
    chain = initial_prompt | model_with_tools
    result = chain.invoke({"input": state["input"]}, config)

    if not isinstance(result, AIMessage):
        raise ValueError("Invalid result from model. Expected AIMessage.")

    if isinstance(result.tool_calls, list) and len(result.tool_calls) > 0:
        parsed_tools = tools_parser.invoke(result, config)
        return {
            "tool_calls": parsed_tools
        }
    else:
        return {
            "result": str(result.content),
            "input": str(state["input"].content) if hasattr(state["input"], 'content') else str(state["input"])
        }


def invoke_tools_or_return(state: GenerativeUIState) -> str:
    if "result" in state and isinstance(state["result"], str):
        return END
    elif "tool_calls" in state and isinstance(state["tool_calls"], list):
        return "invoke_tools"
    else:
        raise ValueError("Invalid state. No result or tool calls found.")


def invoke_tools(state: GenerativeUIState) -> GenerativeUIState:
    tools_map = {
        "invoice-parser": invoice_parser,
        "execute_query": execute_query,
        "get_stocks_data": get_stocks_data,
    }

    if state["tool_calls"] is not None:
        tool = state["tool_calls"][0]
        selected_tool = tools_map[tool["type"]]
        # Return only serializable data, remove the LangChain objects
        return {
            "tool_result": selected_tool.invoke(tool["args"])
        }
    else:
        raise ValueError("No tool calls found in state.")


def create_graph() -> Any:
    workflow = StateGraph(GenerativeUIState)

    workflow.add_node("process_input", process_input)  # type: ignore
    workflow.add_node("invoke_model", invoke_model)  # type: ignore
    workflow.add_node("invoke_tools", invoke_tools)
    workflow.add_edge("process_input", "invoke_model")
    workflow.add_conditional_edges("invoke_model", invoke_tools_or_return)
    workflow.set_entry_point("process_input")
    workflow.set_finish_point("invoke_tools")

    graph = workflow.compile()
    return graph
