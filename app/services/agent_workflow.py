from typing import TypedDict, List, Dict, Any, Annotated
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool
from app.config import settings
from app.models.schemas import AgentResponse
import operator


class AgentState(TypedDict):
    """State for the agent workflow"""
    query: str
    messages: Annotated[List, operator.add]
    steps: List[str]
    tools_used: List[str]
    final_answer: str
    metadata: Dict[str, Any]


# Define example tools for the agent
@tool
def calculator(expression: str) -> str:
    """
    Evaluate a mathematical expression safely.

    Args:
        expression: A mathematical expression to evaluate (e.g., "2 + 2", "10 * 5")

    Returns:
        The result of the calculation
    """
    try:
        # Use eval carefully - in production, use a safer math parser
        result = eval(expression, {"__builtins__": {}}, {})
        return f"Result: {result}"
    except Exception as e:
        return f"Error in calculation: {str(e)}"


@tool
def search_knowledge(query: str) -> str:
    """
    Search internal knowledge base for information.

    Args:
        query: Search query string

    Returns:
        Search results from knowledge base
    """
    # Placeholder - integrate with your actual search system
    return f"Searched knowledge base for: '{query}'. This is a placeholder response."


@tool
def generate_code(description: str, language: str = "python") -> str:
    """
    Generate code based on a description.

    Args:
        description: Description of what the code should do
        language: Programming language (default: python)

    Returns:
        Generated code snippet
    """
    return f"# Generated {language} code for: {description}\n# This is a placeholder implementation"


class AgentWorkflow:
    """
    Agentic workflow using LangGraph for complex multi-step tasks.
    The agent can reason, use tools, and execute multi-step plans.
    """

    def __init__(self):
        self.llm = ChatOllama(
            model=settings.agent_model,
            base_url=settings.ollama_base_url,
            temperature=0.7,
        )

        self.tools = [calculator, search_knowledge, generate_code]
        self.tool_node = ToolNode(self.tools)

        # Bind tools to LLM
        self.llm_with_tools = self.llm.bind_tools(self.tools)

        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the agent workflow graph"""
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("agent", self._agent_node)
        workflow.add_node("tools", self.tool_node)
        workflow.add_node("finalize", self._finalize_node)

        # Define edges and routing
        workflow.set_entry_point("agent")

        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "continue": "tools",
                "end": "finalize"
            }
        )

        workflow.add_edge("tools", "agent")
        workflow.add_edge("finalize", END)

        return workflow.compile()

    def _agent_node(self, state: AgentState) -> AgentState:
        """Agent reasoning and decision node"""
        messages = state.get("messages", [])

        if not messages:
            # Initial system message
            system_msg = SystemMessage(content="""You are a helpful AI agent that can reason through problems and use tools to accomplish tasks.

Available tools:
- calculator: For mathematical calculations
- search_knowledge: To search the knowledge base
- generate_code: To generate code snippets

Think step-by-step and use tools when needed. Be thorough and accurate.""")

            user_msg = HumanMessage(content=state["query"])
            messages = [system_msg, user_msg]

        # Get response from LLM
        response = self.llm_with_tools.invoke(messages)

        # Add step tracking
        state["steps"].append(f"Agent reasoning: {response.content[:100]}...")

        return {
            "messages": [response],
            "steps": state["steps"],
            "tools_used": state.get("tools_used", []),
            "final_answer": state.get("final_answer", ""),
            "metadata": state.get("metadata", {}),
            "query": state["query"]
        }

    def _should_continue(self, state: AgentState) -> str:
        """Determine if agent should continue or end"""
        messages = state["messages"]
        last_message = messages[-1]

        # Check if the last message has tool calls
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            # Track tools being used
            for tool_call in last_message.tool_calls:
                state["tools_used"].append(tool_call["name"])
            return "continue"

        return "end"

    def _finalize_node(self, state: AgentState) -> AgentState:
        """Finalize the agent response"""
        messages = state["messages"]
        last_message = messages[-1]

        final_answer = last_message.content if hasattr(last_message, "content") else str(last_message)

        state["final_answer"] = final_answer
        state["steps"].append("Finalized response")

        return state

    def execute(self, query: str, metadata: Dict[str, Any] = None) -> AgentResponse:
        """
        Execute the agent workflow for a given query

        Args:
            query: User's query
            metadata: Optional metadata

        Returns:
            AgentResponse with the result
        """
        initial_state: AgentState = {
            "query": query,
            "messages": [],
            "steps": ["Started agent workflow"],
            "tools_used": [],
            "final_answer": "",
            "metadata": metadata or {}
        }

        # Run the graph
        final_state = self.graph.invoke(initial_state)

        return AgentResponse(
            answer=final_state["final_answer"],
            steps=final_state["steps"],
            tools_used=list(set(final_state["tools_used"])),  # Remove duplicates
            metadata=final_state["metadata"]
        )

    def get_graph(self):
        """Get the compiled LangGraph workflow for visualization"""
        return self.graph


# Singleton instance
_agent_instance = None


def get_agent_workflow() -> AgentWorkflow:
    """Get or create the agent workflow singleton"""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = AgentWorkflow()
    return _agent_instance
