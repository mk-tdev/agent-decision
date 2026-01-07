from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse, Response
from app.models.schemas import QueryRequest, QueryResponse, HealthCheck
from app.services import get_reasoning_router, get_agent_workflow, get_rag_service, get_document_loader
from app.utils import GraphVisualizer
from datetime import datetime
from typing import Dict, Any
from pathlib import Path

router = APIRouter(prefix="/api/v1", tags=["query"])


@router.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest) -> QueryResponse:
    """
    Process a user query by:
    1. Using reasoning model to route to agent or RAG
    2. Executing the appropriate workflow
    3. Returning the response
    """
    try:
        # Step 1: Route the query using reasoning model
        router_service = get_reasoning_router()
        routing_result = router_service.route_query(request.query, request.metadata)

        # Step 2: Execute based on route decision
        execution_details: Dict[str, Any] = {}

        if routing_result.route == "agent":
            # Execute agentic workflow
            agent = get_agent_workflow()
            agent_response = agent.execute(request.query, request.metadata)

            response_text = agent_response.answer
            execution_details = {
                "type": "agent",
                "steps": agent_response.steps,
                "tools_used": agent_response.tools_used,
                "metadata": agent_response.metadata
            }

        else:  # RAG route
            # Execute RAG Q&A
            rag = get_rag_service()
            rag_response = rag.query(request.query, request.metadata)

            response_text = rag_response.answer
            execution_details = {
                "type": "rag",
                "sources": rag_response.sources,
                "relevance_scores": rag_response.relevance_scores,
                "metadata": rag_response.metadata
            }

        # Step 3: Build and return response
        return QueryResponse(
            query=request.query,
            route_taken=routing_result.route,
            reasoning=routing_result,
            response=response_text,
            execution_details=execution_details,
            timestamp=datetime.now(),
            session_id=request.session_id
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing query: {str(e)}"
        )


@router.get("/health", response_model=HealthCheck)
async def health_check() -> HealthCheck:
    """Check the health status of the system"""
    try:
        # Check if services are available
        router_service = get_reasoning_router()
        agent_service = get_agent_workflow()
        rag_service = get_rag_service()

        return HealthCheck(
            status="healthy",
            models_available={
                "reasoning_router": True,
                "agent_workflow": True,
                "rag_service": True
            },
            vector_store_status="connected"
        )
    except Exception as e:
        return HealthCheck(
            status="unhealthy",
            models_available={
                "reasoning_router": False,
                "agent_workflow": False,
                "rag_service": False
            },
            vector_store_status=f"error: {str(e)}"
        )


@router.get("/documents/stats")
async def get_document_stats() -> Dict[str, Any]:
    """Get statistics about loaded documents"""
    try:
        doc_loader = get_document_loader()
        stats = doc_loader.get_document_stats()
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting document stats: {str(e)}"
        )


@router.get("/graphs/{workflow_type}")
async def get_workflow_graph(workflow_type: str):
    """
    Get the workflow graph visualization as HTML page with Mermaid diagram

    Args:
        workflow_type: Type of workflow ("reasoning", "agent", or "rag")

    Returns:
        HTML page with interactive Mermaid diagram
    """
    # Map workflow type to file name
    graph_files = {
        "reasoning": "reasoning_router_graph.html",
        "agent": "agent_workflow_graph.html",
        "rag": "rag_service_graph.html"
    }

    if workflow_type not in graph_files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid workflow type. Must be one of: {', '.join(graph_files.keys())}"
        )

    graph_file = Path("graphs") / graph_files[workflow_type]

    if not graph_file.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Graph file not found. Make sure the server has been started and graphs were generated."
        )

    return FileResponse(
        path=str(graph_file),
        media_type="text/html",
        filename=graph_files[workflow_type]
    )


@router.get("/graphs")
async def list_workflow_graphs() -> Dict[str, Any]:
    """List all available workflow graphs"""
    graphs_dir = Path("graphs")
    available_graphs = []

    graph_types = {
        "reasoning_router_graph.html": "reasoning",
        "agent_workflow_graph.html": "agent",
        "rag_service_graph.html": "rag"
    }

    for filename, graph_type in graph_types.items():
        graph_file = graphs_dir / filename
        mermaid_file = graphs_dir / filename.replace('.html', '.mmd')

        if graph_file.exists():
            available_graphs.append({
                "type": graph_type,
                "filename": filename,
                "url": f"/api/v1/graphs/{graph_type}",
                "mermaid_url": f"/api/v1/graphs/{graph_type}/mermaid",
                "size_bytes": graph_file.stat().st_size,
                "has_mermaid_file": mermaid_file.exists()
            })

    return {
        "available_graphs": available_graphs,
        "total_count": len(available_graphs)
    }


@router.get("/graphs/{workflow_type}/mermaid")
async def get_workflow_mermaid(workflow_type: str) -> Dict[str, str]:
    """
    Get the Mermaid diagram syntax for a workflow

    Args:
        workflow_type: Type of workflow ("reasoning", "agent", or "rag")

    Returns:
        Mermaid diagram syntax
    """
    try:
        if workflow_type == "reasoning":
            service = get_reasoning_router()
            graph = service.graph
        elif workflow_type == "agent":
            service = get_agent_workflow()
            graph = service.get_graph()
        elif workflow_type == "rag":
            service = get_rag_service()
            graph = service.get_graph()
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid workflow type. Must be one of: reasoning, agent, rag"
            )

        mermaid = GraphVisualizer.get_mermaid_diagram(graph)

        if not mermaid:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not generate Mermaid diagram"
            )

        return {
            "workflow_type": workflow_type,
            "mermaid": mermaid
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating Mermaid diagram: {str(e)}"
        )
