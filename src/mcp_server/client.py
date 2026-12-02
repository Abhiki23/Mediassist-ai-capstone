"""MCP Client wrapper allowing the LangGraph MCP Agent to call PostgreSQL MCP tools securely."""
from __future__ import annotations

import logging
from typing import Any, Dict

from mcp import ClientSession
from mcp.client.sse import sse_client

from src.config import get_settings

logger = logging.getLogger("mediassist.mcp.client")

ALLOWED_MCP_TOOLS = {
    "get_patient_history",
    "get_appointments",
    "get_lab_results",
    "get_billing_summary",
    "get_patient_summary",
    "get_prescriptions",
    "get_admissions",
    "get_doctor_schedule",
    "search_patients",
    "search_lab_tests",
    "search_doctors",
    "get_insurance_details",
    "get_department_statistics",
}


async def call_mcp_tool(tool_name: str, arguments: Dict[str, Any]) -> str:
    """Invoke a whitelisted tool on the MediAssist MCP Server via SSE transport."""
    if tool_name not in ALLOWED_MCP_TOOLS:
        raise PermissionError(f"Tool '{tool_name}' is blocked by MCP allowlist policy.")

    settings = get_settings()
    try:
        async with sse_client(settings.mcp_server_url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                result = await session.call_tool(tool_name, arguments=arguments)
                texts = [c.text for c in result.content if hasattr(c, "text")]
                return "\n".join(texts) if texts else "{}"
    except Exception as exc:
        logger.error("MCP tool invocation failed (%s): %s", tool_name, exc)
        return f'{{"error": "MCP Server unavailable or query failed: {exc}"}}'
