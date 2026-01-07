# Agent Decision Backend

An intelligent FastAPI backend that uses open-source reasoning models to intelligently route user queries between agentic workflows and RAG-based Q&A using LangGraph.

## Features

- **Intelligent Routing**: Uses DeepSeek-R1 (or other reasoning models) to analyze queries and route them appropriately
- **Agentic Workflows**: Multi-step task execution with tool usage via LangGraph
- **RAG Q&A**: Retrieval-Augmented Generation for knowledge-based questions using LangGraph
- **Automatic Document Loading**: Load and process documents automatically on startup
- **Graph Visualization**: Auto-generated workflow diagrams for all LangGraph flows
- **FastAPI Backend**: Fast, modern API with automatic documentation
- **Open Source Models**: Works with Ollama for local LLM inference

## Architecture

```
User Query → Reasoning Router → Route Decision
                                      ↓
                         ┌────────────┴────────────┐
                         ↓                         ↓
                  Agent Workflow              RAG Q&A
                  (Complex Tasks)         (Knowledge Retrieval)
                         ↓                         ↓
                         └────────────┬────────────┘
                                      ↓
                                  Response
```

## Prerequisites

1. **Python 3.10+**
2. **Ollama** - For running open-source models locally
   ```bash
   # Install Ollama from https://ollama.ai

   # Pull required models
   ollama pull deepseek-r1:1.5b    # Reasoning model
   ollama pull llama3.2:3b          # Agent model
   ```

## Installation

1. **Clone and navigate to the project**:
   ```bash
   cd agent-decision
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

## Configuration

Edit the `.env` file to configure:

```env
# LLM Configuration
OLLAMA_BASE_URL=http://localhost:11434
REASONING_MODEL=deepseek-r1:1.5b
AGENT_MODEL=llama3.2:3b
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Vector Store
CHROMA_PERSIST_DIRECTORY=./chroma_db

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

## Running the Application

1. **Start Ollama** (make sure it's running):
   ```bash
   # Ollama should be running in the background
   ```

2. **Run the FastAPI server**:
   ```bash
   # From the project root
   python -m app.main

   # Or using uvicorn directly
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Access the API**:
   - API: http://localhost:8000
   - Interactive docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## API Endpoints

### POST `/api/v1/query`

Process a user query with intelligent routing.

**Request**:
```json
{
  "query": "What is LangChain?",
  "session_id": "optional-session-id",
  "metadata": {}
}
```

**Response**:
```json
{
  "query": "What is LangChain?",
  "route_taken": "rag",
  "reasoning": {
    "route": "rag",
    "reasoning": "This is a factual question about a framework...",
    "confidence": 0.95,
    "extracted_intent": "Request for information about LangChain"
  },
  "response": "LangChain is a framework for developing applications...",
  "execution_details": {
    "type": "rag",
    "sources": ["docs"],
    "relevance_scores": [0.9, 0.85]
  },
  "timestamp": "2024-01-08T00:00:00",
  "session_id": "optional-session-id"
}
```

### GET `/api/v1/health`

Check system health status.

**Response**:
```json
{
  "status": "healthy",
  "models_available": {
    "reasoning_router": true,
    "agent_workflow": true,
    "rag_service": true
  },
  "vector_store_status": "connected"
}
```

## Project Structure

```
agent-decision/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py         # Configuration
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py          # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── reasoning_router.py # Reasoning-based routing
│   │   ├── agent_workflow.py   # Agentic workflows
│   │   └── rag_service.py      # RAG Q&A
│   ├── routers/
│   │   ├── __init__.py
│   │   └── query.py            # API endpoints
│   └── utils/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## How It Works

### 1. Reasoning Router
- Uses DeepSeek-R1 or similar reasoning models
- Analyzes query complexity and intent
- Routes to either agent workflow or RAG
- Provides confidence scores and reasoning

### 2. Agent Workflow
- Multi-step task execution using LangGraph
- Tool usage (calculator, search, code generation)
- State management
- Step-by-step reasoning

### 3. RAG Q&A
- Vector store with ChromaDB
- Semantic search using embeddings
- Context-aware answers
- Source attribution

## Adding Documents to RAG

You can add documents to the vector store programmatically:

```python
from app.services import get_rag_service
from langchain_core.documents import Document

rag = get_rag_service()

# Add documents
docs = [
    Document(
        page_content="Your content here",
        metadata={"source": "your-source", "topic": "topic"}
    )
]
rag.add_documents(docs)

# Or add texts directly
texts = ["Text 1", "Text 2"]
metadatas = [{"source": "src1"}, {"source": "src2"}]
rag.add_texts(texts, metadatas)
```

## Customization

### Change Models
Edit `.env` to use different Ollama models:
```env
REASONING_MODEL=llama3.2:3b
AGENT_MODEL=mistral:7b
```

### Add Custom Tools
Edit [app/services/agent_workflow.py](app/services/agent_workflow.py) to add more tools:
```python
@tool
def custom_tool(param: str) -> str:
    """Your tool description"""
    return "result"
```

### Modify Routing Logic
Edit [app/services/reasoning_router.py](app/services/reasoning_router.py) to customize routing criteria.

## Integration with Frontend

The API supports CORS and can be integrated with any frontend:

```javascript
// Example fetch request
const response = await fetch('http://localhost:8000/api/v1/query', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    query: 'What is LangChain?',
    session_id: 'user-123'
  })
});

const data = await response.json();
console.log(data.response);
```

## Troubleshooting

### Ollama Connection Issues
- Ensure Ollama is running: `ollama serve`
- Check the base URL in `.env`

### Model Not Found
- Pull required models: `ollama pull deepseek-r1:1.5b`

### Vector Store Issues
- Delete `chroma_db/` directory and restart to recreate

## License

MIT

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.
