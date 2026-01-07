# Workflow Graph Visualizations - Mermaid Format

This directory contains automatically generated visualizations of the LangGraph workflows using **Mermaid diagrams** - a text-based format that works everywhere.

## Generated Files

When you start the application, the following files are automatically created:

### Mermaid Files (.mmd)
1. **reasoning_router_graph.mmd** - Text-based Mermaid diagram
2. **agent_workflow_graph.mmd** - Text-based Mermaid diagram
3. **rag_service_graph.mmd** - Text-based Mermaid diagram

### HTML Files (.html)
1. **reasoning_router_graph.html** - Interactive HTML visualization
2. **agent_workflow_graph.html** - Interactive HTML visualization
3. **rag_service_graph.html** - Interactive HTML visualization

## Why Mermaid?

✅ **Zero Dependencies**: No GraphViz or system packages needed
✅ **Text-Based**: Version control friendly, easy to diff
✅ **Universal**: Renders in GitHub, GitLab, VS Code, and documentation tools
✅ **Interactive**: HTML files have clickable, zoomable diagrams
✅ **Editable**: Just edit the text file to customize

## Accessing Graphs

### Method 1: Open HTML Files Locally

```bash
# macOS
open reasoning_router_graph.html

# Linux
xdg-open reasoning_router_graph.html

# Windows
start reasoning_router_graph.html
```

### Method 2: View Mermaid Source

```bash
cat rag_service_graph.mmd
```

Example:
```mermaid
graph TD
  __start__ --> retrieve
  retrieve --> format_context
  format_context --> generate_answer
  generate_answer --> __end__
```

### Method 3: Via API Endpoints

#### List All Graphs
```bash
curl http://localhost:8000/api/v1/graphs
```

#### View HTML in Browser
```
http://localhost:8000/api/v1/graphs/reasoning
http://localhost:8000/api/v1/graphs/agent
http://localhost:8000/api/v1/graphs/rag
```

#### Get Mermaid Syntax
```bash
curl http://localhost:8000/api/v1/graphs/rag/mermaid
```

## Using in Documentation

### GitHub/GitLab Markdown

Mermaid is natively supported! Just paste the syntax:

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

### VS Code

Install the **Mermaid Preview** extension to preview `.mmd` files.

### Online Editor

Visit https://mermaid.live and paste your `.mmd` content to:
- View interactively
- Edit the diagram
- Export as PNG/SVG
- Share with others

## File Descriptions

### Reasoning Router Graph
Shows the query analysis and routing decision flow:
- Analyze user query with reasoning model
- Extract intent and determine complexity
- Route to Agent (complex) or RAG (simple)

### Agent Workflow Graph
Shows the agentic execution with tools:
- Agent reasoning
- Tool selection and execution
- Iterative loop for multi-step tasks
- Final answer preparation

### RAG Service Graph
Shows the retrieval-augmented generation pipeline:
- Retrieve relevant documents from vector store
- Format retrieved documents into context
- Generate answer using LLM with context

## Regenerating Graphs

Graphs are automatically regenerated every time you start the server:

```bash
python run.py
```

No manual regeneration needed!

## Troubleshooting

### No Files in Directory

**Problem**: Directory is empty after starting server

**Solution**:
1. Check server logs for errors during startup
2. Ensure services initialized properly
3. Look for "Exporting workflow graphs" message
4. Check file permissions

### HTML Not Rendering

**Problem**: HTML file opens but diagram doesn't appear

**Solution**:
1. Check browser console for errors
2. Ensure internet connection (Mermaid.js loads from CDN)
3. Try a different browser
4. Check if `.mmd` file has valid syntax

## Customization

### Edit Diagrams

Since `.mmd` files are text, you can edit them directly:

```bash
nano rag_service_graph.mmd
```

Add comments, annotations, or simplify for presentations.

### Change Theme

Edit the HTML files to change the Mermaid theme:
- `default` - Standard blue theme
- `dark` - Dark mode
- `forest` - Green theme
- `neutral` - Grayscale

## Integration

### Frontend Integration

```javascript
// Fetch and display Mermaid diagram
fetch('http://localhost:8000/api/v1/graphs/rag/mermaid')
  .then(r => r.json())
  .then(data => {
    // Render with mermaid.js
    mermaid.render('graph-svg', data.mermaid);
  });
```

### Embed in Iframe

```html
<iframe src="http://localhost:8000/api/v1/graphs/rag"
        width="100%"
        height="600px">
</iframe>
```

## Best Practices

1. ✅ **Commit `.mmd` files** to version control (they're text)
2. ✅ **Ignore `.html` files** in `.gitignore` (can be regenerated)
3. ✅ **Use in documentation** by pasting Mermaid syntax
4. ✅ **Share `.mmd` files** with team for easy viewing
5. ✅ **Edit directly** when you need to annotate

## Resources

- **Mermaid Documentation**: https://mermaid.js.org/
- **Mermaid Live Editor**: https://mermaid.live
- **GitHub Mermaid Support**: https://github.blog/2022-02-14-include-diagrams-markdown-files-mermaid/
- **Complete Guide**: See [GRAPH_VISUALIZATION.md](../GRAPH_VISUALIZATION.md)

## Notes

- ✅ No system dependencies required
- ✅ Works on all platforms
- ✅ Version control friendly
- ✅ Automatic generation on startup
- ✅ Multiple access methods (files, API, browser)

Simple, powerful, and works everywhere! 🎉
