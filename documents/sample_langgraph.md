# LangGraph Documentation

## Overview

LangGraph is a library for building stateful, multi-actor applications with LLMs. It extends LangChain with the ability to create cyclical graphs and manage complex state across multiple steps.

## Why LangGraph?

Traditional LLM applications follow a linear flow, but many real-world applications require more complex patterns:

- **Cyclical Flows**: Agents that can loop back and retry
- **Branching Logic**: Different paths based on conditions
- **Parallel Execution**: Run multiple agents concurrently
- **State Management**: Maintain and update state across steps

## Core Concepts

### State Graphs

A StateGraph defines the structure of your application with nodes (steps) and edges (transitions).

```python
from langgraph.graph import StateGraph

workflow = StateGraph(MyState)
workflow.add_node("step1", step1_function)
workflow.add_node("step2", step2_function)
workflow.add_edge("step1", "step2")
```

### State

State is a TypedDict that gets passed between nodes. Each node can read and modify the state.

```python
from typing import TypedDict

class MyState(TypedDict):
    messages: list
    user_input: str
    result: str
```

### Nodes

Nodes are functions that process the state and return updated state.

```python
def my_node(state: MyState) -> MyState:
    # Process state
    state["result"] = "processed"
    return state
```

### Conditional Edges

Route to different nodes based on conditions.

```python
def should_continue(state):
    if state["done"]:
        return "end"
    return "continue"

workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "continue": "tools",
        "end": END
    }
)
```

## Common Patterns

### Agent Executor Pattern

Build agents that can use tools and make decisions iteratively.

### Map-Reduce Pattern

Process data in parallel then combine results.

### Human-in-the-Loop

Pause execution for human approval or input.

### Multi-Agent Collaboration

Multiple specialized agents working together.

## Advantages Over Simple Chains

1. **Flexibility**: Handle complex, non-linear workflows
2. **Observability**: Track state at each step
3. **Error Handling**: Retry logic and fallback paths
4. **Scalability**: Parallel execution capabilities
5. **Control**: Fine-grained control over execution flow

## Example: Agent with Tools

```python
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

workflow = StateGraph(AgentState)

workflow.add_node("agent", agent_node)
workflow.add_node("tools", ToolNode(tools))

workflow.set_entry_point("agent")

workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "continue": "tools",
        "end": END
    }
)

workflow.add_edge("tools", "agent")

app = workflow.compile()
```

## Integration with LangChain

LangGraph seamlessly integrates with LangChain components:
- Use LangChain's LLMs and ChatModels
- Leverage LangChain's tools and toolkits
- Combine with LangChain's memory systems
- Use LangChain's document loaders and retrievers

## When to Use LangGraph

Use LangGraph when you need:
- Complex agent workflows
- Conditional routing
- Iterative refinement
- Multi-step reasoning
- State management across steps
- Error recovery and retries
