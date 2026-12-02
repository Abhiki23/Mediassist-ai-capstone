"""Module 3: Multi-Agent Nodes (Planner, Multimodal, Retriever, MCP, Reasoning, Evaluation)."""
from __future__ import annotations

import asyncio
import json
import logging
import re
from typing import Any, Dict, List

from langchain_core.messages import HumanMessage, SystemMessage

from src.config import get_settings
from src.evaluation.judge import evaluate_response_with_llm
from src.guardrails.safety import check_input_guardrails, check_output_guardrails
from src.logging_utils import track_latency
from src.mcp_server.client import ALLOWED_MCP_TOOLS, call_mcp_tool
from src.multimodal.vision import MedicalVisionAnalyzer
from src.rag.retriever import EnterpriseRAGRetriever
from src.agents.state import MediAssistState

logger = logging.getLogger("mediassist.agents")

_retriever_instance: EnterpriseRAGRetriever | None = None
_vision_instance: MedicalVisionAnalyzer | None = None


def get_llm():
    settings = get_settings()
    if settings.llm_provider == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(
            api_key=settings.groq_api_key,
            model=settings.groq_model,
            temperature=settings.llm_temperature,
        )
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
        temperature=settings.llm_temperature,
    )


def get_retriever() -> EnterpriseRAGRetriever:
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = EnterpriseRAGRetriever()
    return _retriever_instance


def get_vision() -> MedicalVisionAnalyzer:
    global _vision_instance
    if _vision_instance is None:
        _vision_instance = MedicalVisionAnalyzer()
    return _vision_instance


PLANNER_PROMPT = """You are the Planner Agent for MediAssist AI, an enterprise hospital copilot.
Given the user query and whether an image was uploaded, decide which specialist agents to invoke and which MCP PostgreSQL tools to call.
Available MCP tools:
- get_patient_history(patient_id)
- get_appointments(patient_id, branch_name)
- get_lab_results(patient_id, abnormal_only)
- get_billing_summary(patient_id, insurance_provider)
- get_patient_summary(patient_id)
- get_prescriptions(patient_id)
- get_admissions(department_name, year)
- get_doctor_schedule(doctor_name)
- search_patients(query)
- search_lab_tests(test_name, abnormal_only)
- search_doctors(specialty, branch_name)
- get_insurance_details(patient_id, provider_name)
- get_department_statistics(year)

Return ONLY valid JSON:
{
  "subtasks": ["..."],
  "required_agents": ["multimodal", "retriever", "mcp"],
  "mcp_tool_calls": [{"tool": "get_patient_history", "args": {"patient_id": "P10025"}}]
}
"""


def planner_node(state: MediAssistState) -> MediAssistState:
    timings = dict(state.get("timings_ms", {}))
    trace = list(state.get("agent_trace", []))
    query = state["user_query"]

    with track_latency("planner_agent", timings):
        # Input Guardrail check first
        if get_settings().enable_guardrails:
            is_safe, flags = check_input_guardrails(query)
            if not is_safe:
                trace.append("PlannerAgent -> Blocked by Input Guardrails")
                return {
                    "guardrail_flags": flags,
                    "final_answer": "Your request was blocked by security guardrails due to a suspicious prompt or SQL injection pattern.",
                    "required_agents": [],
                    "agent_trace": trace,
                    "timings_ms": timings,
                }

        # Extract patient_id pattern like P10025 if present
        pid_match = re.search(r"\bP\d{4,6}\b", query, re.IGNORECASE)
        detected_pid = pid_match.group(0).upper() if pid_match else state.get("patient_id")

        llm = get_llm()
        has_image = bool(state.get("uploaded_image_path"))
        try:
            resp = llm.invoke(
                [
                    SystemMessage(content=PLANNER_PROMPT),
                    HumanMessage(
                        content=f"Query: {query}\nDetected patient_id: {detected_pid}\nImage uploaded: {has_image}"
                    ),
                ]
            )
            raw = resp.content.strip().strip("`").replace("json", "", 1).strip()
            plan = json.loads(raw)
        except Exception as exc:
            logger.warning("Planner LLM fallback: %s", exc)
            agents = ["retriever"]
            tool_calls: List[Dict[str, Any]] = []
            if has_image:
                agents.append("multimodal")
            if detected_pid:
                agents.append("mcp")
                tool_calls.append({"tool": "get_patient_summary", "args": {"patient_id": detected_pid}})
            elif any(k in query.lower() for k in ["department", "branch", "admissions", "billing", "insurance"]):
                agents.append("mcp")
                tool_calls.append({"tool": "get_department_statistics", "args": {}})
            plan = {"subtasks": ["Retrieve context", "Synthesize answer"], "required_agents": agents, "mcp_tool_calls": tool_calls}

        if has_image and "multimodal" not in plan.get("required_agents", []):
            plan.setdefault("required_agents", []).append("multimodal")

    trace.append(f"PlannerAgent -> Agents: {plan.get('required_agents', [])}")
    return {
        "patient_id": detected_pid,
        "plan": plan,
        "required_agents": plan.get("required_agents", []),
        "mcp_tool_calls": plan.get("mcp_tool_calls", []),
        "agent_trace": trace,
        "timings_ms": timings,
    }


def multimodal_node(state: MediAssistState) -> MediAssistState:
    timings = dict(state.get("timings_ms", {}))
    trace = list(state.get("agent_trace", []))
    img_path = state.get("uploaded_image_path")
    if not img_path or "multimodal" not in state.get("required_agents", []):
        return {"vision_output": {}, "agent_trace": trace, "timings_ms": timings}

    with track_latency("multimodal_agent", timings):
        vision_out = get_vision().analyze_image(img_path, state["user_query"])
    trace.append(f"MultimodalAgent -> Analyzed {img_path} ({vision_out.get('backend', 'vision')})")
    return {"vision_output": vision_out, "agent_trace": trace, "timings_ms": timings}


def retriever_node(state: MediAssistState) -> MediAssistState:
    timings = dict(state.get("timings_ms", {}))
    trace = list(state.get("agent_trace", []))
    if "retriever" not in state.get("required_agents", []):
        return {"rag_results": [], "agent_trace": trace, "timings_ms": timings}

    with track_latency("retriever_agent", timings):
        hits = get_retriever().hybrid_retrieve(state["user_query"])
    trace.append(f"RetrieverAgent -> Retrieved {len(hits)} grounded document chunks")
    return {"rag_results": hits, "agent_trace": trace, "timings_ms": timings}


def mcp_node(state: MediAssistState) -> MediAssistState:
    timings = dict(state.get("timings_ms", {}))
    trace = list(state.get("agent_trace", []))
    tool_calls = state.get("mcp_tool_calls", [])
    if "mcp" not in state.get("required_agents", []) or not tool_calls:
        return {"mcp_results": [], "agent_trace": trace, "timings_ms": timings}

    results: List[Dict[str, Any]] = []
    with track_latency("mcp_agent", timings):
        for call in tool_calls:
            t_name = call.get("tool", "")
            t_args = call.get("args", {}) or {}
            if t_name not in ALLOWED_MCP_TOOLS:
                results.append({"tool": t_name, "error": "Blocked by allowlist"})
                continue
            raw_out = asyncio.run(call_mcp_tool(t_name, t_args))
            results.append({"tool": t_name, "args": t_args, "output": raw_out})
    trace.append(f"MCPAgent -> Executed {[r['tool'] for r in results]}")
    return {"mcp_results": results, "agent_trace": trace, "timings_ms": timings}


def reasoning_node(state: MediAssistState) -> MediAssistState:
    timings = dict(state.get("timings_ms", {}))
    trace = list(state.get("agent_trace", []))

    rag_ctx = "\n".join(
        f"{r['citation']} (score={r['score']}): {r['content']}" for r in state.get("rag_results", [])
    )
    mcp_ctx = json.dumps(state.get("mcp_results", []), default=str)[:4500]
    vision_ctx = json.dumps(state.get("vision_output", {}), default=str)

    system_msg = (
        "You are MediAssist AI, an enterprise healthcare decision-support copilot. "
        "Synthesize an accurate, structured, citation-grounded response using ONLY the provided "
        "Hospital Documents (RAG), PostgreSQL MCP Data, and Medical Vision Analysis. "
        "Include inline source citations (e.g., [SOP_File.pdf, p.2] or [MCP: get_patient_history]). "
        "Never fabricate patient data, lab values, or policies not present in context."
    )
    user_msg = (
        f"USER QUERY: {state['user_query']}\n\n"
        f"--- HOSPITAL DOCUMENTS (RAG) ---\n{rag_ctx or 'None retrieved'}\n\n"
        f"--- ENTERPRISE POSTGRESQL (MCP) ---\n{mcp_ctx or 'None queried'}\n\n"
        f"--- VISION ANALYSIS (MULTIMODAL) ---\n{vision_ctx or 'None provided'}"
    )

    with track_latency("reasoning_agent", timings):
        llm = get_llm()
        resp = llm.invoke([SystemMessage(content=system_msg), HumanMessage(content=user_msg)])
        draft = resp.content

    trace.append("ReasoningAgent -> Synthesized grounded clinical/operational response")
    return {"draft_answer": draft, "agent_trace": trace, "timings_ms": timings}


def evaluation_node(state: MediAssistState) -> MediAssistState:
    timings = dict(state.get("timings_ms", {}))
    trace = list(state.get("agent_trace", []))
    draft = state.get("draft_answer", "")
    settings = get_settings()

    # Output Guardrails
    guard = check_output_guardrails(draft) if settings.enable_guardrails else {
        "safe": True, "warnings": [], "sanitized_response": draft
    }
    final_text = str(guard["sanitized_response"])
    flags = list(state.get("guardrail_flags", [])) + list(guard["warnings"])

    eval_metrics: Dict[str, Any] = {}
    if settings.enable_llm_judge:
        combined_context = json.dumps(
            {
                "mcp": state.get("mcp_results", []),
                "rag": state.get("rag_results", []),
                "vision": state.get("vision_output", {}),
            },
            default=str,
        )
        with track_latency("evaluation_agent", timings):
            eval_metrics = evaluate_response_with_llm(
                get_llm(), state["user_query"], combined_context, final_text
            )
    trace.append(
        f"EvaluationAgent -> Faithfulness={eval_metrics.get('faithfulness', 'N/A')}, "
        f"HallucinationRisk={eval_metrics.get('hallucination_risk', 'N/A')}"
    )
    return {
        "final_answer": final_text,
        "evaluation": eval_metrics,
        "guardrail_flags": flags,
        "agent_trace": trace,
        "timings_ms": timings,
    }
