"""
Graph visualization utility for LangGraph workflows using Mermaid diagrams.
Generates text-based Mermaid representations that can be rendered anywhere.
"""
from typing import Optional
from pathlib import Path


class GraphVisualizer:
    """Utility class for visualizing LangGraph workflows using Mermaid"""

    @staticmethod
    def get_mermaid_diagram(graph) -> Optional[str]:
        """
        Get Mermaid diagram syntax for the graph

        Args:
            graph: Compiled LangGraph workflow

        Returns:
            Mermaid diagram string or None
        """
        try:
            # Get the mermaid representation from LangGraph
            mermaid = graph.get_graph().draw_mermaid()
            return mermaid
        except Exception as e:
            print(f"Error generating Mermaid diagram: {e}")
            return None

    @staticmethod
    def save_mermaid_file(graph, output_path: str) -> bool:
        """
        Save Mermaid diagram to a .mmd file

        Args:
            graph: Compiled LangGraph workflow
            output_path: Path to save the .mmd file

        Returns:
            True if successful, False otherwise
        """
        try:
            mermaid = GraphVisualizer.get_mermaid_diagram(graph)
            if not mermaid:
                return False

            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)

            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(mermaid)

            print(f"Mermaid diagram saved to {output_path}")
            return True

        except Exception as e:
            print(f"Error saving Mermaid file: {e}")
            return False

    @staticmethod
    def save_all_graphs(reasoning_router, agent_workflow, rag_service, output_dir: str = "./graphs"):
        """
        Save all workflow graphs as Mermaid files

        Args:
            reasoning_router: ReasoningRouter instance
            agent_workflow: AgentWorkflow instance
            rag_service: RAGService instance
            output_dir: Directory to save graphs
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        success_count = 0
        total_count = 3

        # Save reasoning router graph
        try:
            router_graph = reasoning_router.graph
            if GraphVisualizer.save_mermaid_file(
                router_graph,
                str(output_path / "reasoning_router_graph.mmd")
            ):
                success_count += 1
        except Exception as e:
            print(f"Error saving reasoning router graph: {e}")

        # Save agent workflow graph
        try:
            agent_graph = agent_workflow.get_graph()
            if GraphVisualizer.save_mermaid_file(
                agent_graph,
                str(output_path / "agent_workflow_graph.mmd")
            ):
                success_count += 1
        except Exception as e:
            print(f"Error saving agent workflow graph: {e}")

        # Save RAG service graph
        try:
            rag_graph = rag_service.get_graph()
            if GraphVisualizer.save_mermaid_file(
                rag_graph,
                str(output_path / "rag_service_graph.mmd")
            ):
                success_count += 1
        except Exception as e:
            print(f"Error saving RAG service graph: {e}")

        print(f"Saved {success_count}/{total_count} graphs to {output_path}")

    @staticmethod
    def get_mermaid_html(mermaid_code: str, title: str = "Workflow Graph") -> str:
        """
        Generate standalone HTML file with Mermaid diagram

        Args:
            mermaid_code: Mermaid diagram syntax
            title: Title for the HTML page

        Returns:
            HTML string with embedded Mermaid diagram
        """
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 2px solid #007bff;
            padding-bottom: 10px;
        }}
        .mermaid {{
            text-align: center;
            margin: 20px 0;
        }}
        .info {{
            background-color: #e7f3ff;
            border-left: 4px solid #007bff;
            padding: 10px;
            margin: 10px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{title}</h1>
        <div class="info">
            <p><strong>Note:</strong> This is an automatically generated workflow visualization using Mermaid.</p>
        </div>
        <div class="mermaid">
{mermaid_code}
        </div>
    </div>
    <script>
        mermaid.initialize({{ startOnLoad: true, theme: 'default' }});
    </script>
</body>
</html>"""
        return html

    @staticmethod
    def save_html_visualizations(reasoning_router, agent_workflow, rag_service, output_dir: str = "./graphs"):
        """
        Save all workflow graphs as standalone HTML files

        Args:
            reasoning_router: ReasoningRouter instance
            agent_workflow: AgentWorkflow instance
            rag_service: RAGService instance
            output_dir: Directory to save HTML files
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        workflows = [
            (reasoning_router.graph, "reasoning_router_graph.html", "Reasoning Router Workflow"),
            (agent_workflow.get_graph(), "agent_workflow_graph.html", "Agent Workflow"),
            (rag_service.get_graph(), "rag_service_graph.html", "RAG Service Workflow")
        ]

        for graph, filename, title in workflows:
            try:
                mermaid = GraphVisualizer.get_mermaid_diagram(graph)
                if mermaid:
                    html = GraphVisualizer.get_mermaid_html(mermaid, title)
                    html_path = output_path / filename
                    with open(html_path, 'w', encoding='utf-8') as f:
                        f.write(html)
                    print(f"HTML visualization saved to {html_path}")
            except Exception as e:
                print(f"Error saving HTML for {title}: {e}")


def export_graphs_on_startup(reasoning_router, agent_workflow, rag_service):
    """
    Export all workflow graphs on application startup as Mermaid files and HTML

    Args:
        reasoning_router: ReasoningRouter instance
        agent_workflow: AgentWorkflow instance
        rag_service: RAGService instance
    """
    try:
        print("Exporting workflow graphs as Mermaid diagrams...")

        # Save Mermaid text files
        GraphVisualizer.save_all_graphs(
            reasoning_router,
            agent_workflow,
            rag_service,
            output_dir="./graphs"
        )

        # Save HTML visualizations
        GraphVisualizer.save_html_visualizations(
            reasoning_router,
            agent_workflow,
            rag_service,
            output_dir="./graphs"
        )

        print("✅ Workflow graphs exported successfully")
    except Exception as e:
        print(f"⚠️  Error exporting graphs: {e}")
        print("Continuing without graph export...")
