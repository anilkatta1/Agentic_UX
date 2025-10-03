# GenUI Python - Development Guide

A comprehensive guide for developing with the GenUI Python application, covering backend LangGraph integration, frontend components, and the complete development workflow.

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Prerequisites](#prerequisites)
- [Development Setup](#development-setup)
- [Backend Development](#backend-development)
- [Frontend Development](#frontend-development)
- [LangGraph Integration](#langgraph-integration)
- [Component System](#component-system)
- [API Integration](#api-integration)
- [Testing](#testing)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)

## Architecture Overview

```
┌─────────────────┐    HTTP/WebSocket    ┌─────────────────┐
│   Frontend      │◄────────────────────►│   Backend       │
│   (Next.js)     │                      │   (FastAPI)     │
│                 │                      │                 │
│ • React UI      │                      │ • LangGraph     │
│ • AI Components │                      │ • Groq Models   │
│ • Streaming     │                      │ • LangServe     │
└─────────────────┘                      └─────────────────┘
```

### Key Components

- **Backend**: FastAPI server with LangGraph chains and Groq integration
- **Frontend**: Next.js application with AI streaming components
- **Communication**: HTTP REST API + Server-Sent Events (SSE) for streaming
- **AI Models**: Groq's open-source models (llama-3.1-8b-instant, etc.)

## Prerequisites

### Required Tools

1. **Python 3.10+** (recommended: 3.11)
2. **Node.js 18+** and npm/yarn
3. **uv** (Python package manager) - `pip install uv`
4. **Git**

### API Keys

- **Groq API Key**: Get from [console.groq.com](https://console.groq.com)
- **Optional**: Geocode API key for weather tool

## Development Setup

### 1. Clone and Setup Environment

```bash
# Clone the repository
git clone <repository-url>
cd gen-ui-python

# Create Python virtual environment with uv
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install Python dependencies
cd backend
uv pip install -e .
```

### 2. Environment Configuration

Create `backend/.env` file:

```env
GROQ_API_KEY=your_groq_api_key_here
GEOCODE_API_KEY=your_geocode_api_key_here  # Optional
```

### 3. Frontend Setup

```bash
cd frontend
npm install
# or
yarn install
```

### 4. Start Development Servers

```bash
# Terminal 1: Backend
cd backend
source ../.venv/bin/activate
python -m gen_ui_backend.server

# Terminal 2: Frontend
cd frontend
npm run dev
```

Access the application at:
- Frontend: http://localhost:3000 (or 3001 if 3000 is busy)
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Playground: http://localhost:8000/chat/playground/

## Backend Development

### Project Structure

```
backend/
├── gen_ui_backend/
│   ├── __init__.py
│   ├── server.py              # FastAPI server
│   ├── chain.py               # Main LangGraph chain
│   ├── chat_types.py          # Pydantic models
│   ├── tools/                 # LangChain tools
│   │   ├── github.py
│   │   ├── invoice.py
│   │   └── weather.py
│   └── charts/                # Chart generation logic
│       ├── chain.py
│       └── schema.py
├── pyproject.toml
└── .env
```

### Core Files Explained

#### `server.py` - FastAPI Server
```python
# Main server configuration
app = FastAPI(title="Gen UI Backend")
add_routes(app, runnable, path="/chat", playground_type="chat")
```

**Key Features:**
- CORS configuration for frontend communication
- LangServe integration for AI endpoints
- Environment variable loading
- Input transformation wrapper

#### `chain.py` - LangGraph Chain
```python
# Main conversation chain
def create_graph() -> Any:
    workflow = StateGraph(GenerativeUIState)
    workflow.add_node("process_input", process_input)
    workflow.add_node("invoke_model", invoke_model)
    workflow.add_node("invoke_tools", invoke_tools)
    # ... workflow configuration
```

**Key Components:**
- **State Management**: `GenerativeUIState` TypedDict
- **Input Processing**: Converts frontend format to internal format
- **Model Integration**: Groq model with tool binding
- **Tool Execution**: GitHub, Invoice, Weather tools

### Adding New Tools

1. **Create Tool File** (`tools/new_tool.py`):
```python
from langchain_core.tools import tool
from pydantic import BaseModel, Field

class NewToolInput(BaseModel):
    param1: str = Field(description="Parameter description")

@tool("new-tool", args_schema=NewToolInput)
def new_tool(param1: str) -> dict:
    """Tool description for the AI model."""
    # Tool implementation
    return {"result": f"Processed {param1}"}
```

2. **Import in Chain** (`chain.py`):
```python
from gen_ui_backend.tools.new_tool import new_tool

# Add to tools list
tools = [github_repo, invoice_parser, weather_data, new_tool]
```

3. **Update System Prompt**:
```python
system_prompt = """
You have access to tools for specific tasks:
- new-tool: For [tool purpose]
...
"""
```

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes | Groq API key for AI models |
| `GEOCODE_API_KEY` | No | For weather tool geocoding |

## Frontend Development

### Project Structure

```
frontend/
├── app/
│   ├── page.tsx               # Main chat page
│   ├── agent.tsx              # Backend integration
│   ├── layout.tsx             # App layout
│   └── charts/                # Chart-specific pages
├── components/
│   ├── prebuilt/              # AI components
│   │   ├── chat.tsx           # Main chat interface
│   │   ├── message.tsx        # Message components
│   │   ├── github.tsx         # GitHub tool UI
│   │   ├── invoice.tsx        # Invoice tool UI
│   │   └── weather.tsx        # Weather tool UI
│   └── ui/                    # Base UI components
├── utils/
│   ├── client.tsx             # Client-side utilities
│   └── server.tsx             # Server-side utilities
└── package.json
```

### Core Components

#### `app/agent.tsx` - Backend Integration
```typescript
// Main agent function that connects to backend
async function agent(inputs: {
  input: string;
  chat_history: [role: string, content: string][];
  file?: { base64: string; extension: string };
}) {
  const remoteRunnable = new RemoteRunnable({
    url: "http://localhost:8000/chat",
  });
  
  return streamRunnableUI(remoteRunnable, inputs, {
    eventHandlers: [
      handleInvokeModelEvent,
      handleInvokeToolsEvent,
      handleChatModelStreamEvent,
      handleChainStreamEvent,  // Our custom handler
    ],
  });
}
```

**Event Handlers:**
- `handleInvokeModelEvent`: Handles AI model responses
- `handleInvokeToolsEvent`: Handles tool execution results
- `handleChatModelStreamEvent`: Handles streaming text
- `handleChainStreamEvent`: Handles our backend's chain events

#### `components/prebuilt/chat.tsx` - Chat Interface
```typescript
export default function Chat() {
  const actions = useActions<typeof EndpointsContext>();
  const [elements, setElements] = useState<JSX.Element[]>([]);
  
  async function onSubmit(input: string) {
    const element = await actions.agent({
      input,
      chat_history: history,
      file: selectedFile ? { base64, extension } : undefined,
    });
    
    // Add to UI elements
    newElements.push(
      <div key={history.length}>
        <HumanMessageText content={input} />
        <div>{element.ui}</div>
      </div>
    );
  }
}
```

### Adding New Tool Components

1. **Create Tool Component** (`components/prebuilt/new_tool.tsx`):
```typescript
interface NewToolProps {
  param1: string;
  result: any;
}

export function NewTool({ param1, result }: NewToolProps) {
  return (
    <div className="tool-result">
      <h3>New Tool Result</h3>
      <p>Parameter: {param1}</p>
      <pre>{JSON.stringify(result, null, 2)}</pre>
    </div>
  );
}

export function NewToolLoading() {
  return <div>Loading new tool...</div>;
}
```

2. **Register in Agent** (`app/agent.tsx`):
```typescript
const TOOL_COMPONENT_MAP: ToolComponentMap = {
  "new-tool": {
    loading: (props?: any) => <NewToolLoading {...props} />,
    final: (props?: any) => <NewTool {...props} />,
  },
  // ... other tools
};
```

## LangGraph Integration

### Understanding the Flow

```mermaid
graph TD
    A[Frontend Input] --> B[process_input]
    B --> C[invoke_model]
    C --> D{Tool Call?}
    D -->|Yes| E[invoke_tools]
    D -->|No| F[Return Result]
    E --> F
    F --> G[Frontend Display]
```

### State Management

```python
class GenerativeUIState(TypedDict, total=False):
    input: HumanMessage                    # User input
    messages: Optional[List[HumanMessage]] # For frontend compatibility
    result: Optional[str]                  # Plain text response
    tool_calls: Optional[List[dict]]       # Tool calls from model
    tool_result: Optional[dict]            # Tool execution result
```

### Event Flow

1. **Frontend** sends: `{"input": [{"type": "human", "content": "Hi"}]}`
2. **Backend** processes through LangGraph nodes
3. **Backend** streams events: `on_chain_start`, `on_chain_stream`, `on_chain_end`
4. **Frontend** receives and displays via event handlers

### Custom Event Handlers

```typescript
const handleChainStreamEvent = (event: StreamEvent, fields: EventHandlerFields) => {
  if (event.event !== "on_chain_stream") return;
  
  if (event.data.chunk.result) {
    if (!fields.callbacks[event.run_id]) {
      const textStream = createStreamableValue();
      fields.ui.append(<AIMessage value={textStream.value} />);
      fields.callbacks[event.run_id] = textStream;
    }
    fields.callbacks[event.run_id].append(event.data.chunk.result);
  }
};
```

## Component System

### AI Components

AI components are special React components that handle streaming data from the backend:

```typescript
// Streaming text component
export function AIMessage(props: { value: StreamableValue<string> }) {
  const [data] = useStreamableValue(props.value);
  return data ? <AIMessageText content={data} /> : null;
}

// Tool result component
export function GitHub({ repo, result }: GitHubProps) {
  return (
    <div className="github-result">
      <h3>Repository: {repo}</h3>
      <div>{/* Render GitHub data */}</div>
    </div>
  );
}
```

### Component Lifecycle

1. **Loading State**: Component shows loading UI
2. **Streaming**: Real-time updates as data arrives
3. **Final State**: Complete data display

### Styling

Components use Tailwind CSS classes:
```typescript
<div className="flex mr-auto w-fit max-w-[700px] bg-blue-400 rounded-md px-2 py-1 mt-3">
  <p className="text-normal text-gray-50 text-left break-words">
    <Markdown>{props.content}</Markdown>
  </p>
</div>
```

## API Integration

### Backend API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/chat/invoke` | POST | Single request/response |
| `/chat/stream_events` | POST | Streaming events |
| `/chat/playground/` | GET | Interactive playground |
| `/docs` | GET | API documentation |

### Request Format

```typescript
// Frontend to Backend
{
  "input": [
    {"type": "human", "content": "Hello"},
    {"type": "ai", "content": "Hi there!"},
    {"type": "human", "content": "What's the weather?"}
  ]
}
```

### Response Format

```typescript
// Backend to Frontend (Streaming)
{
  "event": "on_chain_stream",
  "data": {
    "chunk": {
      "result": "The weather is sunny today!",
      "input": "What's the weather?"
    }
  },
  "run_id": "uuid-here"
}
```

### Error Handling

```typescript
// Frontend error handling
try {
  const element = await actions.agent({ input, chat_history });
} catch (error) {
  console.error("Agent error:", error);
  // Show error UI
}
```

## Testing

### Backend Testing

```bash
# Test the chain directly
cd backend
python -c "
from gen_ui_backend.chain import create_graph
graph = create_graph()
result = graph.invoke({'input': [{'type': 'human', 'content': 'Hi'}]})
print(result)
"

# Test API endpoints
curl -X POST http://localhost:8000/chat/invoke \
  -H "Content-Type: application/json" \
  -d '{"input": [{"type": "human", "content": "Hello"}]}'
```

### Frontend Testing

```bash
# Run frontend tests
cd frontend
npm test

# Test component rendering
npm run test:components
```

### Integration Testing

```bash
# Test full flow
# 1. Start backend
# 2. Start frontend
# 3. Open browser to http://localhost:3000
# 4. Send test message
# 5. Verify response appears
```

## Deployment

### Backend Deployment

```bash
# Build for production
cd backend
uv pip install -e .

# Run with production server
uvicorn gen_ui_backend.server:app --host 0.0.0.0 --port 8000
```

### Frontend Deployment

```bash
# Build for production
cd frontend
npm run build

# Start production server
npm start
```

### Environment Variables

Set production environment variables:
```bash
export GROQ_API_KEY=your_production_key
export GEOCODE_API_KEY=your_production_key
```

## Troubleshooting

### Common Issues

#### 1. 422 Unprocessable Entity
**Cause**: Input format mismatch between frontend and backend
**Solution**: Check input transformation in `server.py` and `chain.py`

#### 2. React Serialization Warnings
**Cause**: LangChain objects with `toJSON` methods
**Solution**: Ensure all outputs are serialized to plain objects

#### 3. No Response in UI
**Cause**: Event handler mismatch
**Solution**: Verify event types match between backend and frontend

#### 4. Tool Errors
**Cause**: Missing API keys or tool implementation issues
**Solution**: Add fallback responses in tool functions

### Debug Mode

```bash
# Backend debug
cd backend
PYTHONPATH=. python -m gen_ui_backend.server --debug

# Frontend debug
cd frontend
DEBUG=* npm run dev
```

### Logging

```python
# Backend logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Frontend logging
console.log("Debug info:", data);
```

## Best Practices

### Backend Development

1. **Always serialize outputs** to avoid React warnings
2. **Use proper error handling** in tools
3. **Test chains independently** before integration
4. **Keep system prompts clear** about tool usage
5. **Use environment variables** for configuration

### Frontend Development

1. **Handle loading states** for better UX
2. **Implement proper error boundaries**
3. **Use TypeScript** for type safety
4. **Test event handlers** thoroughly
5. **Optimize for streaming** performance

### Integration

1. **Test end-to-end** regularly
2. **Monitor API responses** for format changes
3. **Keep event types synchronized**
4. **Document API changes**
5. **Use consistent naming** conventions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes following the patterns above
4. Test thoroughly
5. Submit a pull request

## Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangServe Documentation](https://langchain-ai.github.io/langserve/)
- [Groq API Documentation](https://console.groq.com/docs)
- [Next.js Documentation](https://nextjs.org/docs)
- [React Server Components](https://react.dev/reference/rsc/server-components)

---

This guide covers the complete development workflow for the GenUI Python application. For specific questions or advanced use cases, refer to the individual component documentation or create an issue in the repository.
