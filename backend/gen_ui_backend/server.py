import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langserve import add_routes
from langchain_core.runnables import RunnableLambda
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from typing import List, Dict, Any

from gen_ui_backend.chain import create_graph
from gen_ui_backend.input_types import ChatInput

# Load environment variables from .env file
load_dotenv()


def start() -> None:
    app = FastAPI(
        title="Agentic UX Backend",
        version="1.0",
        description="A simple api server using Langchain's Runnable interfaces",
    )

    # Configure CORS
    origins = [
        "http://localhost",
        "http://localhost:3000",
    ]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    graph = create_graph()

    # Create a simple wrapper that handles the input transformation
    def chat_wrapper(input_data):
        # Handle the input format that LangServe sends
        if isinstance(input_data, list):
            # LangServe is sending the array directly - pass it to process_input
            return graph.invoke({"input": input_data})
        elif isinstance(input_data, dict) and "input" in input_data:
            # Already in the correct format
            return graph.invoke(input_data)
        else:
            raise ValueError(f"Unsupported input format: {input_data}")
    
    # Use RunnableLambda to wrap the function
    from langchain_core.runnables import RunnableLambda
    runnable = RunnableLambda(chat_wrapper)
    
    add_routes(app, runnable, path="/chat", playground_type="chat")
    print("Starting server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    start()
