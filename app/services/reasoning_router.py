from typing import TypedDict, Literal, Dict, Any
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langgraph.graph import StateGraph, END
from app.config import settings
from app.models.schemas import ReasoningResult
import json


class RouterState(TypedDict):
    """State for the reasoning router graph"""
    query: str
    route: str
    reasoning: str
    confidence: float
    extracted_intent: str
    metadata: Dict[str, Any]


class ReasoningRouter:
    """
    Reasoning-based router that uses an open-source reasoning model (e.g., DeepSeek-R1)
    to analyze queries and route them to either agentic workflows or RAG Q&A.
    """

    def __init__(self):
        self.reasoning_model = ChatOllama(
            model=settings.reasoning_model,
            base_url=settings.ollama_base_url,
            temperature=0.1,
        )

        self.routing_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an intelligent routing system that analyzes user queries and decides whether they should be handled by:

1. **AGENT WORKFLOW**: For complex tasks requiring multi-step reasoning, tool usage, or actions such as:
   - Data analysis or computation
   - Information gathering from multiple sources
   - Tasks requiring multiple steps or decision-making
   - Code generation or problem-solving
   - Planning or scheduling
   - Actions that modify state or trigger operations

2. **RAG Q&A**: For knowledge retrieval and straightforward question-answering such as:
   - Factual questions about stored documents
   - Definition lookups
   - Simple information retrieval
   - Questions with straightforward answers in the knowledge base
   - Documentation or reference queries

Analyze the query deeply using chain-of-thought reasoning. Consider:
- Complexity: Is it a simple lookup or complex task?
- Intent: What is the user trying to accomplish?
- Required capabilities: Does it need reasoning, tools, or just retrieval?

Respond ONLY with valid JSON in this exact format:
{{
    "route": "agent" or "rag",
    "reasoning": "detailed explanation of your decision",
    "confidence": 0.0 to 1.0,
    "extracted_intent": "concise description of user intent"
}}"""),
            ("human", "Query: {query}\n\nAnalyze this query and provide routing decision:")
        ])

        self.chain = self.routing_prompt | self.reasoning_model
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph routing graph"""
        workflow = StateGraph(RouterState)

        # Add nodes
        workflow.add_node("analyze", self._analyze_query)
        workflow.add_node("route_decision", self._make_routing_decision)

        # Define edges
        workflow.set_entry_point("analyze")
        workflow.add_edge("analyze", "route_decision")
        workflow.add_edge("route_decision", END)

        return workflow.compile()

    def _analyze_query(self, state: RouterState) -> RouterState:
        """Analyze the query using the reasoning model"""
        query = state["query"]

        # Invoke reasoning model
        response = self.chain.invoke({"query": query})

        # Parse the response
        try:
            # Extract JSON from response content
            content = response.content if hasattr(response, 'content') else str(response)

            # Try to extract JSON from markdown code blocks
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            result = json.loads(content)

            state["route"] = result.get("route", "rag")
            state["reasoning"] = result.get("reasoning", "No reasoning provided")
            state["confidence"] = float(result.get("confidence", 0.5))
            state["extracted_intent"] = result.get("extracted_intent", query)

        except (json.JSONDecodeError, Exception) as e:
            # Fallback to RAG if parsing fails
            print(f"Error parsing reasoning output: {e}")
            state["route"] = "rag"
            state["reasoning"] = f"Failed to parse reasoning model output. Defaulting to RAG. Error: {str(e)}"
            state["confidence"] = 0.3
            state["extracted_intent"] = query

        return state

    def _make_routing_decision(self, state: RouterState) -> RouterState:
        """Validate and finalize routing decision"""
        # Ensure route is valid
        if state["route"] not in ["agent", "rag"]:
            state["route"] = "rag"
            state["confidence"] = max(0.3, state["confidence"] - 0.2)

        # Add decision metadata
        state["metadata"]["routing_completed"] = True

        return state

    def route_query(self, query: str, metadata: Dict[str, Any] = None) -> ReasoningResult:
        """
        Route a query using the reasoning model and LangGraph workflow

        Args:
            query: User's query
            metadata: Optional metadata

        Returns:
            ReasoningResult with routing decision
        """
        initial_state: RouterState = {
            "query": query,
            "route": "",
            "reasoning": "",
            "confidence": 0.0,
            "extracted_intent": "",
            "metadata": metadata or {}
        }

        # Run the graph
        final_state = self.graph.invoke(initial_state)

        return ReasoningResult(
            route=final_state["route"],
            reasoning=final_state["reasoning"],
            confidence=final_state["confidence"],
            extracted_intent=final_state["extracted_intent"]
        )


# Singleton instance
_router_instance = None


def get_reasoning_router() -> ReasoningRouter:
    """Get or create the reasoning router singleton"""
    global _router_instance
    if _router_instance is None:
        _router_instance = ReasoningRouter()
    return _router_instance
