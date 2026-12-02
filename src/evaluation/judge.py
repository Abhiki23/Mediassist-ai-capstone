"""Module 6: LLM-as-a-Judge Evaluation & Observability."""
from __future__ import annotations

import json
import logging
from typing import Any, Dict

from langchain_core.messages import HumanMessage, SystemMessage

logger = logging.getLogger("mediassist.evaluation")

JUDGE_SYSTEM_PROMPT = """You are an enterprise healthcare AI Quality Auditor (LLM-as-a-Judge).
Evaluate the assistant's response strictly against the provided retrieved context (RAG + MCP DB + Vision).
Return ONLY valid JSON with these exact keys:
{
  "answer_quality": <float 0.0-1.0>,
  "faithfulness": <float 0.0-1.0>,
  "grounding_score": <float 0.0-1.0>,
  "response_relevance": <float 0.0-1.0>,
  "hallucination_risk": "<low|medium|high>",
  "confidence_score": <float 0.0-1.0>,
  "rationale": "<1-2 sentence audit summary>"
}
"""


def evaluate_response_with_llm(
    llm: Any,
    user_query: str,
    retrieved_context: str,
    assistant_answer: str,
) -> Dict[str, Any]:
    """Score faithfulness, grounding, hallucination risk, and relevance using LLM-as-a-Judge."""
    prompt = (
        f"USER QUERY:\n{user_query}\n\n"
        f"RETRIEVED CONTEXT:\n{retrieved_context[:6000]}\n\n"
        f"ASSISTANT ANSWER:\n{assistant_answer}"
    )
    try:
        result = llm.invoke(
            [SystemMessage(content=JUDGE_SYSTEM_PROMPT), HumanMessage(content=prompt)]
        )
        raw = result.content.strip()
        if raw.startswith("```"):
            raw = raw.strip("`").replace("json", "", 1).strip()
        parsed = json.loads(raw)
        return parsed
    except Exception as exc:
        logger.warning("LLM-as-a-Judge fallback triggered: %s", exc)
        has_context = bool(retrieved_context.strip())
        return {
            "answer_quality": 0.75 if has_context else 0.5,
            "faithfulness": 0.8 if has_context else 0.5,
            "grounding_score": 0.8 if has_context else 0.4,
            "response_relevance": 0.8,
            "hallucination_risk": "low" if has_context else "medium",
            "confidence_score": 0.75 if has_context else 0.5,
            "rationale": "Fallback heuristic score used because judge JSON parsing failed.",
        }
