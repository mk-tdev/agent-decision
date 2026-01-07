# Quick Start Guide

Get your Agent Decision Backend up and running in 5 minutes!

## Prerequisites

1. **Python 3.10+** installed
2. **Ollama** installed and running
   - Download from: https://ollama.ai
   - Or install via: `curl -fsSL https://ollama.com/install.sh | sh`

## Step 1: Pull Required Models

```bash
# Pull the reasoning model (DeepSeek-R1)
ollama pull deepseek-r1:1.5b

# Pull the agent model (Llama 3.2)
ollama pull llama3.2:3b

# Verify models are available
ollama list
```

## Step 2: Install Dependencies

```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

## Step 3: Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# The defaults work out of the box!
# Edit .env only if you need custom settings
```

## Step 4: Add Your Documents (Optional)

The system comes with sample documents, but you can add your own:

```bash
# Documents are automatically loaded from ./documents directory
# Supported formats: .txt, .md, .pdf, .csv, .json

# Example: Add your own documents
cp /path/to/your/docs/*.md ./documents/
```

## Step 5: Start the Server

```bash
# Option 1: Using the convenience script
python run.py

# Option 2: Using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see output like:

```
INFO - Starting Agent Decision Backend...
INFO - Auto-loading documents enabled. Loading documents...
INFO - Loaded 3 documents from sample_langchain.md
INFO - Loaded 2 documents from sample_langgraph.md
INFO - Split 5 documents into 12 chunks
INFO - ✅ Successfully loaded 5 documents (12 chunks) from 4 files
INFO - 🚀 Server ready at http://0.0.0.0:8000
INFO - 📚 API docs: http://0.0.0.0:8000/docs
```

## Step 6: Test the API

### Using the Interactive Docs

1. Open http://localhost:8000/docs in your browser
2. Try the `/api/v1/health` endpoint to verify everything is working
3. Test the `/api/v1/query` endpoint with a sample query

### Using curl

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Test RAG query (should route to RAG)
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is LangChain?",
    "session_id": "test-123"
  }'

# Test Agent query (should route to Agent)
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Calculate 25 * 17 + 43",
    "session_id": "test-123"
  }'

# Check document stats
curl http://localhost:8000/api/v1/documents/stats
```

### Using Python

```python
import requests

# Test query
response = requests.post(
    "http://localhost:8000/api/v1/query",
    json={"query": "What is LangChain?"}
)

result = response.json()
print(f"Route: {result['route_taken']}")
print(f"Answer: {result['response']}")
print(f"Reasoning: {result['reasoning']['reasoning']}")
```

### Using the Test Script

```bash
# Run the included test script
python test_api.py
```

## Expected Behavior

### RAG Queries (Routed to RAG)
Questions about known information should be routed to RAG:
- "What is LangChain?"
- "Explain RAG"
- "What are the features of FastAPI?"

Response will include:
- Answer based on documents
- Source attribution
- Relevance scores

### Agent Queries (Routed to Agent)
Complex tasks should be routed to the agent workflow:
- "Calculate 15 * 23 + 47"
- "Generate Python code for a factorial function"
- "Plan a multi-step data analysis"

Response will include:
- Step-by-step execution
- Tools used
- Detailed reasoning

## Troubleshooting

### Problem: "Connection refused" to Ollama

**Solution:**
```bash
# Make sure Ollama is running
ollama serve

# Check if it's accessible
curl http://localhost:11434/api/tags
```

### Problem: Model not found

**Solution:**
```bash
# Pull the required models
ollama pull deepseek-r1:1.5b
ollama pull llama3.2:3b
```

### Problem: No documents loaded

**Solution:**
- Check that `AUTO_LOAD_DOCUMENTS=True` in `.env`
- Verify files exist in `./documents` directory
- Check file extensions are supported (`.txt`, `.md`, `.pdf`, `.csv`, `.json`)

### Problem: Slow responses

**Solution:**
- The first request is slower (model loading)
- Subsequent requests are much faster
- Consider using smaller models for faster responses

## Next Steps

1. **Add Your Documents**: Place your own documents in `./documents`
2. **Integrate Frontend**: Connect your chat UI to the API
3. **Customize Models**: Try different Ollama models
4. **Add Custom Tools**: Extend the agent with new capabilities
5. **Tune Routing**: Adjust the reasoning model's routing logic

## Configuration Options

Key settings in `.env`:

```env
# Use different models
REASONING_MODEL=llama3.2:3b
AGENT_MODEL=mistral:7b

# Disable auto-loading
AUTO_LOAD_DOCUMENTS=False

# Adjust chunk size
CHUNK_SIZE=500
CHUNK_OVERLAP=100

# Change server settings
PORT=3000
DEBUG=False
```

## API Endpoints Summary

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/docs` | GET | Interactive API documentation |
| `/api/v1/health` | GET | Health check |
| `/api/v1/query` | POST | Process user query |
| `/api/v1/documents/stats` | GET | Document statistics |

## Performance Tips

1. **First Request**: The first request will be slower as models load into memory
2. **Concurrent Requests**: The system handles concurrent requests efficiently
3. **Caching**: Responses are not cached by default (add caching if needed)
4. **Production**: Use Gunicorn with Uvicorn workers for production

## Production Deployment

```bash
# Install gunicorn
pip install gunicorn

# Run with multiple workers
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

## Getting Help

- Check the [README.md](README.md) for detailed documentation
- Review [DOCUMENT_LOADING.md](DOCUMENT_LOADING.md) for document management
- Open an issue on GitHub if you encounter problems

## Success Indicators

You're all set when you see:

✅ Ollama models downloaded and running
✅ Server starts without errors
✅ Documents loaded successfully
✅ Health check returns "healthy"
✅ Test queries return appropriate responses
✅ Routing works correctly (RAG vs Agent)

Happy building! 🚀
