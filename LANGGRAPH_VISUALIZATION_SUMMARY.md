# LangGraph + Mermaid Visualization Summary

## What Was Implemented

I've successfully refactored your Agent Decision Backend to use **LangGraph for all workflows** and added **automatic Mermaid diagram visualization** - a simple, text-based approach with zero system dependencies.

## 🔄 Major Changes

### 1. RAG Service Refactored to LangGraph

**Before**: Simple chain-based RAG implementation
**After**: Full LangGraph state machine with three nodes

**File**: [app/services/rag_service.py](app/services/rag_service.py)

**New Structure**:
```python
class RAGState(TypedDict):
    question: str
    retrieved_docs: List[Document]
    context: str
    answer: str
    sources: List[str]
    relevance_scores: List[float]
    metadata: Dict[str, Any]

# Graph Flow:
retrieve → format_context → generate_answer
```

### 2. Mermaid-Based Graph Visualization

**File**: [app/utils/graph_visualizer.py](app/utils/graph_visualizer.py)

**Why Mermaid?**
- ✅ **Zero Dependencies**: No GraphViz, no system packages needed
- ✅ **Text-Based**: Version control friendly
- ✅ **Universal**: Works in GitHub, GitLab, VS Code, docs
- ✅ **Simple**: Just uses `graph.get_graph().draw_mermaid()`

**Capabilities**:
- Export workflows as `.mmd` files (Mermaid syntax)
- Generate standalone HTML files with interactive diagrams
- API access to Mermaid syntax
- Automatic generation on startup

### 3. API Endpoints for Graph Access

**New Endpoints** in [app/routers/query.py](app/routers/query.py):

| Endpoint | Description |
|----------|-------------|
| `GET /api/v1/graphs` | List all available graphs |
| `GET /api/v1/graphs/{type}` | View HTML diagram (reasoning/agent/rag) |
| `GET /api/v1/graphs/{type}/mermaid` | Get Mermaid syntax as JSON |

### 4. Automatic Export on Startup

**File**: [app/main.py](app/main.py)

On application startup, the system now:
1. Initializes all services
2. Exports Mermaid diagrams to `./graphs/`
3. Generates HTML visualizations
4. Logs success/failure
5. Continues even if export fails

**Generated Files**:
- `./graphs/reasoning_router_graph.mmd` - Mermaid text
- `./graphs/reasoning_router_graph.html` - Interactive HTML
- `./graphs/agent_workflow_graph.mmd` - Mermaid text
- `./graphs/agent_workflow_graph.html` - Interactive HTML
- `./graphs/rag_service_graph.mmd` - Mermaid text
- `./graphs/rag_service_graph.html` - Interactive HTML

## 📊 Visualization Examples

### RAG Workflow (Mermaid)

```mermaid
graph TD
  __start__ --> retrieve
  retrieve --> format_context
  format_context --> generate_answer
  generate_answer --> __end__
```

**Nodes**:
1. **retrieve**: Search vector store for relevant documents
2. **format_context**: Format retrieved docs into context string
3. **generate_answer**: Generate answer using LLM with context

### Agent Workflow (Mermaid)

```mermaid
graph TD
  __start__ --> agent
  agent --> should_continue
  should_continue -->|continue| tools
  should_continue -->|end| finalize
  tools --> agent
  finalize --> __end__
```

**Nodes**:
1. **agent**: LLM reasoning and decision-making
2. **tools**: Execute selected tools
3. **finalize**: Prepare final answer

**Special**: Cyclical flow for iterative tool usage

## 🎯 How to Use

### 1. Start Server (Graphs Auto-Generate)

```bash
python run.py
```

Logs:
```
INFO - Exporting workflow graphs as Mermaid diagrams...
Mermaid diagram saved to ./graphs/reasoning_router_graph.mmd
HTML visualization saved to ./graphs/reasoning_router_graph.html
...
✅ Workflow graphs exported successfully
```

### 2. View in Browser

```bash
# Open HTML files directly
open graphs/rag_service_graph.html

# Or via browser
open http://localhost:8000/api/v1/graphs/rag
```

### 3. View Mermaid Source

```bash
# View the Mermaid text file
cat graphs/rag_service_graph.mmd
```

### 4. Use in Documentation

Copy-paste Mermaid syntax directly into markdown:

```markdown
## RAG Workflow

\```mermaid
graph TD
  __start__ --> retrieve
  retrieve --> format_context
  format_context --> generate_answer
  generate_answer --> __end__
\```
```

GitHub/GitLab will render it automatically!

### 5. Access Via API

```bash
# List all graphs
curl http://localhost:8000/api/v1/graphs

# Get Mermaid syntax
curl http://localhost:8000/api/v1/graphs/rag/mermaid

# Download HTML
curl http://localhost:8000/api/v1/graphs/rag -o rag.html
```

## 📦 Dependencies

**Removed**: ❌ `pygraphviz`, ❌ `pillow`, ❌ GraphViz system package

**No new dependencies needed!** Everything uses built-in LangGraph features.

## 🔍 Technical Details

### All Services Use LangGraph

1. **Reasoning Router** ([reasoning_router.py](app/services/reasoning_router.py))
   - Already used LangGraph ✅
   - Uses `.graph.get_graph().draw_mermaid()`

2. **Agent Workflow** ([agent_workflow.py](app/services/agent_workflow.py))
   - Already used LangGraph ✅
   - Added `get_graph()` method

3. **RAG Service** ([rag_service.py](app/services/rag_service.py))
   - **Refactored to LangGraph** ✨
   - State machine with typed state
   - Added `get_graph()` method

### Graph Visualization Process

```python
# In app/utils/graph_visualizer.py
def get_mermaid_diagram(graph):
    # Simple! Uses LangGraph's built-in method
    return graph.get_graph().draw_mermaid()

def save_mermaid_file(graph, output_path):
    mermaid = get_mermaid_diagram(graph)
    # Save as .mmd text file
    with open(output_path, 'w') as f:
        f.write(mermaid)

def save_html(graph, output_path):
    mermaid = get_mermaid_diagram(graph)
    # Wrap in HTML with Mermaid.js
    html = get_mermaid_html(mermaid)
    with open(output_path, 'w') as f:
        f.write(html)
```

## 📚 Documentation

Updated comprehensive guides:

1. **[GRAPH_VISUALIZATION.md](GRAPH_VISUALIZATION.md)**
   - Complete Mermaid visualization guide
   - API usage examples
   - Integration tips
   - Troubleshooting

2. **[graphs/README.md](graphs/README.md)**
   - Quick reference for graph directory
   - File formats explained

3. **[LANGGRAPH_VISUALIZATION_SUMMARY.md](LANGGRAPH_VISUALIZATION_SUMMARY.md)**
   - This document
   - Implementation summary

## 🚀 Benefits

### 1. Simplicity
- No system dependencies to install
- No compilation issues
- Works on all platforms immediately

### 2. Version Control Friendly
- Text-based `.mmd` files
- Easy to diff changes
- Commit-friendly

### 3. Universal Compatibility
- Renders in GitHub/GitLab markdown
- Works in VS Code with extension
- Supported by doc tools (MkDocs, Docusaurus)
- Can be edited online at https://mermaid.live

### 4. Integration
- Embed HTML iframes in frontends
- Fetch Mermaid syntax via API
- Use mermaid.js for custom rendering

### 5. Maintainability
- Simpler codebase
- Fewer dependencies
- Less potential for errors

## 🔄 Migration Notes

### Backwards Compatibility

✅ **No Breaking Changes** to API endpoints:
- `POST /api/v1/query` - Works exactly the same
- All response models unchanged
- Internal implementation improved

### What's Different

**Graph Output**:
- **Before**: Would need PNG files with pygraphviz
- **After**: `.mmd` text files + `.html` interactive files

**Installation**:
- **Before**: Required GraphViz system package + pygraphviz + pillow
- **After**: Zero additional dependencies! ✨

**File Format**:
- **Before**: `.png` binary images
- **After**: `.mmd` text + `.html` standalone pages

## 🎨 Customization Options

### Change Mermaid Theme

Edit [app/utils/graph_visualizer.py](app/utils/graph_visualizer.py):

```python
mermaid.initialize({
    startOnLoad: true,
    theme: 'dark'  # Options: 'default', 'forest', 'dark', 'neutral'
});
```

### Edit Diagrams Manually

Since `.mmd` files are text:

```bash
# Edit directly
nano graphs/rag_service_graph.mmd

# Add comments or annotations
# Simplify for presentations
# Customize node labels
```

### Use Online Editor

1. Copy `.mmd` file content
2. Go to https://mermaid.live
3. Paste and edit
4. Export as PNG/SVG if needed

## 📈 Use Cases

### 1. Documentation

```markdown
# Architecture

Our RAG pipeline follows this flow:

\```mermaid
graph TD
  __start__ --> retrieve
  retrieve --> format_context
  format_context --> generate_answer
  generate_answer --> __end__
\```
```

### 2. Pull Requests

Include `.mmd` files in PRs to show workflow changes.

### 3. Presentations

Use generated HTML files or export from Mermaid Live Editor.

### 4. Team Collaboration

Share `.mmd` files - everyone can view without installing anything.

### 5. Debugging

Trace execution flow visually while debugging issues.

## ✅ Testing

Test the new features:

```bash
# 1. Start server (graphs auto-generate)
python run.py

# 2. Check files created
ls graphs/
# Should see: *.mmd and *.html files

# 3. View Mermaid source
cat graphs/rag_service_graph.mmd

# 4. Open HTML in browser
open graphs/rag_service_graph.html

# 5. Test API
curl http://localhost:8000/api/v1/graphs
curl http://localhost:8000/api/v1/graphs/rag/mermaid

# 6. View in browser
open http://localhost:8000/api/v1/graphs/rag
```

## 📝 Summary

**What You Now Have**:
- ✅ All workflows using LangGraph (consistent architecture)
- ✅ RAG service refactored with state management
- ✅ **Zero-dependency Mermaid visualization** ✨
- ✅ Text-based `.mmd` files (version control friendly)
- ✅ Interactive HTML files (standalone viewing)
- ✅ API endpoints to access diagrams
- ✅ Works in GitHub/GitLab markdown
- ✅ No system packages required
- ✅ No breaking changes to existing API

**Files Changed**:
- `app/services/rag_service.py` - Refactored to use LangGraph
- `app/services/agent_workflow.py` - Added `get_graph()` method
- `app/utils/graph_visualizer.py` - Simplified to Mermaid-only
- `app/routers/query.py` - Updated for HTML/Mermaid
- `app/main.py` - Graph export on startup
- `requirements.txt` - **Removed** pygraphviz and pillow
- `.gitignore` - Updated for `.mmd` and `.html`

**Files Added**:
- `GRAPH_VISUALIZATION.md` - Complete Mermaid guide
- `LANGGRAPH_VISUALIZATION_SUMMARY.md` - This summary
- `graphs/README.md` - Graph directory docs

**Files Removed**:
- `INSTALLATION_GRAPHVIZ.md` - No longer needed!

## 🎉 Advantages

| Aspect | Before (PyGraphViz) | After (Mermaid) |
|--------|---------------------|-----------------|
| **Installation** | Complex (system packages) | ✅ Zero dependencies |
| **Platform** | Platform-specific issues | ✅ Works everywhere |
| **Version Control** | Binary PNG files | ✅ Text-based .mmd |
| **GitHub/GitLab** | Just shows image | ✅ Native rendering |
| **Editing** | Need to regenerate | ✅ Edit text directly |
| **File Size** | 10KB+ per image | ✅ < 1KB text files |
| **Sharing** | Email images | ✅ Copy-paste text |
| **Documentation** | Separate files | ✅ Embed in markdown |

Everything is simpler, more maintainable, and works everywhere! 🚀
