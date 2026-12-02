"""LangGraph StateGraph orchestrating all 6 MediAssist AI agents."""
from __future__ import annotations

from langgraph.graph import END, StateGraph

from src.agents.nodes import (
    evaluation_node,
    mcp_node,
    multimodal_node,
    planner_node,
    reasoning_node,
    retriever_node,
)
from src.agents.state import MediAssistState


def _route_after_planner(state: MediAssistState) -> str:
    if state.get("guardrail_flags") and state.get("final_answer"):
        return "blocked"
    return "continue"


def build_mediassist_graph():
    """Compile the end-to-end LangGraph workflow."""
    graph = StateGraph(MediAssistState)

    graph.add_node("planner", planner_node)
    graph.add_node("multimodal", multimodal_node)
    graph.add_node("retriever", retriever_node)
    graph.add_node("mcp", mcp_node)
    graph.add_node("reasoning", reasoning_node)
    graph.add_node("evaluation", evaluation_node)

    graph.set_entry_point("planner")
    graph.add_conditional_edges(
        "planner",
        _route_after_planner,
        {"blocked": END, "continue": "multimodal"},
    )
    graph.add_edge("multimodal", "retriever")
    graph.add_edge("retriever", "mcp")
    graph.add_edge("mcp", "reasoning")
    graph.add_edge("reasoning", "evaluation")
    graph.add_edge("evaluation", END)

    return graph.compile()


mediassist_workflow = build_mediassist_graph()
