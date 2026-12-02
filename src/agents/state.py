"""Shared LangGraph state definition for the MediAssist AI Multi-Agent System."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict


class MediAssistState(TypedDict, total=False):
    user_query: str
    uploaded_image_path: Optional[str]
    uploaded_pdf_path: Optional[str]
    patient_id: Optional[str]

    # Planner outputs
    plan: Dict[str, Any]
    required_agents: List[str]
    mcp_tool_calls: List[Dict[str, Any]]

    # Specialist agent outputs
    vision_output: Dict[str, Any]
    rag_results: List[Dict[str, Any]]
    mcp_results: List[Dict[str, Any]]

    # Synthesis, Evaluation & Guardrails
    draft_answer: str
    final_answer: str
    evaluation: Dict[str, Any]
    guardrail_flags: List[str]

    # Observability traces
    agent_trace: List[str]
    timings_ms: Dict[str, float]
