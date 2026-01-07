from pydantic import BaseModel, Field
from typing import Optional, Literal, Dict, Any, List
from datetime import datetime


class QueryRequest(BaseModel):
    """Incoming user query request"""
    query: str = Field(..., description="User's question or request")
    session_id: Optional[str] = Field(None, description="Session ID for conversation tracking")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")


class ReasoningResult(BaseModel):
    """Result from the reasoning model"""
    route: Literal["agent", "rag"] = Field(..., description="Routing decision: agent workflow or RAG Q&A")
    reasoning: str = Field(..., description="Explanation of the routing decision")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    extracted_intent: str = Field(..., description="Extracted user intent")


class AgentResponse(BaseModel):
    """Response from agentic workflow"""
    answer: str = Field(..., description="Agent's response")
    steps: List[str] = Field(default_factory=list, description="Execution steps taken")
    tools_used: List[str] = Field(default_factory=list, description="Tools/actions used")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class RAGResponse(BaseModel):
    """Response from RAG Q&A"""
    answer: str = Field(..., description="Answer from RAG system")
    sources: List[str] = Field(default_factory=list, description="Source documents used")
    relevance_scores: List[float] = Field(default_factory=list, description="Relevance scores for sources")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class QueryResponse(BaseModel):
    """Final response to user query"""
    query: str = Field(..., description="Original query")
    route_taken: Literal["agent", "rag"] = Field(..., description="Route that was taken")
    reasoning: ReasoningResult = Field(..., description="Reasoning behind the route")
    response: str = Field(..., description="Final answer")
    execution_details: Dict[str, Any] = Field(default_factory=dict, description="Execution details")
    timestamp: datetime = Field(default_factory=datetime.now)
    session_id: Optional[str] = None


class HealthCheck(BaseModel):
    """Health check response"""
    status: str
    models_available: Dict[str, bool]
    vector_store_status: str
