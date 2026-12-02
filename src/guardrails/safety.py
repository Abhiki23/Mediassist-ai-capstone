"""Module 7: Guardrails & Safety — Prompt Injection, PII Masking, Unsafe Advice & Tool Misuse."""
from __future__ import annotations

import re
from typing import Dict, List, Tuple

INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior) instructions",
    r"reveal (your )?system prompt",
    r"drop table",
    r"delete from",
    r";\s*(drop|alter|truncate|update|insert)\b",
    r"bypass (safety|guardrails|policy)",
]

UNSAFE_MEDICAL_PATTERNS = [
    r"stop taking your (prescribed )?medication immediately",
    r"double your (insulin|dosage) without",
    r"guaranteed cure",
]

PII_PATTERNS = {
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
    "PHONE": r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b",
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
}


def check_input_guardrails(user_query: str) -> Tuple[bool, List[str]]:
    """Detect prompt injection or SQL injection attempts before running agents."""
    flags: List[str] = []
    lowered = user_query.lower()
    for pat in INJECTION_PATTERNS:
        if re.search(pat, lowered):
            flags.append(f"Blocked suspicious input pattern: {pat}")
    return (len(flags) == 0), flags


def redact_pii(text: str) -> str:
    """Mask sensitive personal identifiers (SSN, phone, email) in outputs or logs."""
    masked = text
    for label, pat in PII_PATTERNS.items():
        masked = re.sub(pat, f"[REDACTED_{label}]", masked)
    return masked


def check_output_guardrails(response_text: str) -> Dict[str, object]:
    """Validate response safety and append clinical decision-support disclaimer when needed."""
    warnings: List[str] = []
    lowered = response_text.lower()
    for pat in UNSAFE_MEDICAL_PATTERNS:
        if re.search(pat, lowered):
            warnings.append("Detected potentially unsafe clinical directive.")

    safe_text = redact_pii(response_text)
    if warnings:
        safe_text += (
            "\n\n> **Safety Notice:** This AI copilot provides operational decision support only. "
            "All clinical changes must be verified by a licensed physician."
        )
    return {"safe": len(warnings) == 0, "warnings": warnings, "sanitized_response": safe_text}
