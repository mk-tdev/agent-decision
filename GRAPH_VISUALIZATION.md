# Graph Visualization Guide - Mermaid Edition

This guide explains how workflow graph visualizations work using **Mermaid diagrams** - a simple, text-based approach that requires no system dependencies.

## Overview

All three main workflows are automatically visualized as **Mermaid diagrams** when the application starts:
1. **Reasoning Router** - Routes queries to Agent or RAG
2. **Agent Workflow** - Executes complex tasks with tools
3. **RAG Service** - Retrieves and generates answers from documents

## Why Mermaid?

### Benefits

✅ **No System Dependencies**: Pure Python, no need for GraphViz or other tools
✅ **Text-Based**: Version control friendly, easy to diff
✅ **Universal**: Works in GitHub, GitLab, VS Code, documentation tools
✅ **Interactive HTML**: Auto-generated standalone HTML files
✅ **Easy to Share**: Just share the `.mmd` file or HTML

## What Gets Generated

When you start the server, it automatically creates:

### In `./graphs/` Directory

1. **Mermaid Files (.mmd)**:
   - `reasoning_router_graph.mmd` - Text-based Mermaid diagram
   - `agent_workflow_graph.mmd` - Text-based Mermaid diagram
   - `rag_service_graph.mmd` - Text-based Mermaid diagram

2. **HTML Files (.html)**:
   - `reasoning_router_graph.html` - Interactive visualization
   - `agent_workflow_graph.html` - Interactive visualization
   - `rag_service_graph.html` - Interactive visualization

## Quick Start

### 1. Start the Server

```bash
python run.py
```

You'll see in the logs:
```
INFO - Exporting workflow graphs as Mermaid diagrams...
Mermaid diagram saved to ./graphs/reasoning_router_graph.mmd
HTML visualization saved to ./graphs/reasoning_router_graph.html
Mermaid diagram saved to ./graphs/agent_workflow_graph.mmd
HTML visualization saved to ./graphs/agent_workflow_graph.html
Mermaid diagram saved to ./graphs/rag_service_graph.mmd
HTML visualization saved to ./graphs/rag_service_graph.html
Saved 3/3 graphs to ./graphs
✅ Workflow graphs exported successfully
```

### 2. View in Browser

Open the HTML files directly:
```bash
open graphs/rag_service_graph.html  # macOS
xdg-open graphs/rag_service_graph.html  # Linux
start graphs\rag_service_graph.html  # Windows
```

Or via API:
- http://localhost:8000/api/v1/graphs/reasoning
- http://localhost:8000/api/v1/graphs/agent
- http://localhost:8000/api/v1/graphs/rag

### 3. View Mermaid Source

```bash
cat graphs/rag_service_graph.mmd
```

Example output:
```mermaid
%%{init: {'flowchart': {'curve': 'linear'}}}%%
graph TD;
    __start__([<p>__start__</p>]):::first
    retrieve(retrieve)
    format_context(format_context)
    generate_answer(generate_answer)
    __end__([<p>__end__</p>]):::last
    __start__ --> retrieve;
    retrieve --> format_context;
    format_context --> generate_answer;
    generate_answer --> __end__;
```

## API Endpoints

### List All Graphs

```bash
curl http://localhost:8000/api/v1/graphs | jq
```

Response:
```json
{
  "available_graphs": [
    {
      "type": "reasoning",
      "filename": "reasoning_router_graph.html",
      "url": "/api/v1/graphs/reasoning",
      "mermaid_url": "/api/v1/graphs/reasoning/mermaid",
      "size_bytes": 2456,
      "has_mermaid_file": true
    },
    ...
  ],
  "total_count": 3
}
```

### Get Mermaid Syntax

```bash
curl http://localhost:8000/api/v1/graphs/rag/mermaid | jq
```

Response:
```json
{
  "workflow_type": "rag",
  "mermaid": "graph TD\n  __start__ --> retrieve\n  ..."
}
```

### View HTML Visualization

```bash
# In browser
open http://localhost:8000/api/v1/graphs/rag

# Or download
curl http://localhost:8000/api/v1/graphs/rag -o rag_graph.html
```

## Using Mermaid Diagrams

### In GitHub/GitLab Markdown

```markdown
## RAG Workflow

```mermaid
graph TD
  __start__ --> retrieve
  retrieve --> format_context
  format_context --> generate_answer
  generate_answer --> __end__
\```
```

GitHub and GitLab will automatically render this!

### In VS Code

Install the "Mermaid Preview" extension to preview `.mmd` files.

### In Documentation Tools

Most modern documentation tools support Mermaid:
- **MkDocs**: `mkdocs-mermaid2-plugin`
- **Docusaurus**: Built-in support
- **Sphinx**: `sphinxcontrib-mermaid`
- **Hugo**: Built-in with some themes

### Online Editors

- **Mermaid Live Editor**: https://mermaid.live
- Just paste your `.mmd` file content and view/export

## Example Workflows

### RAG Service Flow

```mermaid
graph TD
  __start__ --> retrieve
  retrieve --> format_context
  format_context --> generate_answer
  generate_answer --> __end__
```

**What it does**:
1. **retrieve**: Search vector store for relevant documents
2. **format_context**: Format retrieved docs into context string
3. **generate_answer**: Generate answer using LLM with context

### Agent Workflow

```mermaid
graph TD
  __start__ --> agent
  agent --> should_continue
  should_continue -->|continue| tools
  should_continue -->|end| finalize
  tools --> agent
  finalize --> __end__
```

**What it does**:
1. **agent**: LLM reasoning and decision-making
2. **should_continue**: Check if tools are needed
3. **tools**: Execute selected tools
4. **Loop back** to agent for iterative tool usage
5. **finalize**: Prepare final answer

### Reasoning Router

```mermaid
graph TD
  __start__ --> analyze
  analyze --> route_decision
  route_decision --> __end__
```

**What it does**:
1. **analyze**: Analyze query with reasoning model
2. **route_decision**: Decide between Agent or RAG
3. **Return** routing decision

## Advantages Over PNG/SVG

| Feature | Mermaid | PNG/SVG with pygraphviz |
|---------|---------|-------------------------|
| Installation | ✅ Zero dependencies | ❌ Requires GraphViz system package |
| Version Control | ✅ Text-based, easy diffs | ❌ Binary files |
| GitHub/GitLab | ✅ Native rendering | ❌ Just shows image |
| Editing | ✅ Edit text directly | ❌ Need to regenerate |
| Portability | ✅ Works everywhere | ❌ Platform-specific issues |
| File Size | ✅ Very small (< 1KB) | ❌ Larger (10KB+) |

## Customization

### Change Theme

Edit the HTML template in [app/utils/graph_visualizer.py](app/utils/graph_visualizer.py):

```python
mermaid.initialize({ startOnLoad: true, theme: 'dark' });
# Options: 'default', 'forest', 'dark', 'neutral'
```

### Custom Styling

Add to the `.mermaid` CSS class in the HTML template:

```css
.mermaid {
    background-color: #f9f9f9;
    padding: 20px;
    border-radius: 8px;
}
```

## Integration with Frontend

### Fetch and Display

```javascript
// Get Mermaid syntax
fetch('http://localhost:8000/api/v1/graphs/rag/mermaid')
  .then(r => r.json())
  .then(data => {
    // Render with mermaid.js
    mermaid.render('graph-svg', data.mermaid)
      .then(result => {
        document.getElementById('graph-container').innerHTML = result.svg;
      });
  });
```

### Embed HTML

```html
<iframe src="http://localhost:8000/api/v1/graphs/rag"
        width="100%"
        height="600px"
        frameborder="0">
</iframe>
```

## Troubleshooting

### No Files Generated

**Problem**: `./graphs/` directory is empty

**Solution**:
1. Check server logs for errors
2. Ensure services initialized properly
3. Look for "Exporting workflow graphs" message
4. Check file permissions on `./graphs/` directory

### HTML Not Rendering

**Problem**: HTML file opens but no diagram appears

**Solution**:
1. Check browser console for errors
2. Ensure internet connection (Mermaid.js loads from CDN)
3. Try a different browser
4. Check if `.mmd` file has valid Mermaid syntax

### API Returns 404

**Problem**: `/api/v1/graphs/rag` returns 404

**Solution**:
1. Ensure server has been started at least once
2. Check that HTML files exist: `ls graphs/`
3. Restart server if needed

## Best Practices

1. ✅ **Commit `.mmd` files** to version control (text-based)
2. ✅ **Ignore `.html` files** (can be regenerated)
3. ✅ **Use in documentation** - paste Mermaid syntax in README
4. ✅ **Share `.mmd` files** with team for easy viewing
5. ✅ **Edit directly** if you need to annotate or simplify

## Resources

- **Mermaid Docs**: https://mermaid.js.org/
- **Mermaid Live Editor**: https://mermaid.live
- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **GitHub Mermaid Support**: https://github.blog/2022-02-14-include-diagrams-markdown-files-mermaid/

## Summary

**What You Get**:
- ✅ Zero system dependencies (no GraphViz needed)
- ✅ Text-based `.mmd` files (version control friendly)
- ✅ Interactive HTML files (standalone visualization)
- ✅ API endpoints (programmatic access)
- ✅ Universal compatibility (works everywhere)

**Generated Files**:
- `graphs/*.mmd` - Mermaid diagram source
- `graphs/*.html` - Interactive HTML visualization

**Access Methods**:
- 📁 File system: `open graphs/rag_service_graph.html`
- 🌐 Browser: `http://localhost:8000/api/v1/graphs/rag`
- 🔌 API: `curl http://localhost:8000/api/v1/graphs/rag/mermaid`
- 📝 Markdown: Copy `.mmd` content directly into docs

Simple, powerful, and works everywhere! 🎉
