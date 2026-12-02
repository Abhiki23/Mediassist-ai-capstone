"""FastAPI Backend exposing auth, chat, streaming, PDF ingestion, image upload, and metrics."""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.agents.graph import mediassist_workflow
from src.agents.nodes import get_retriever
from src.api.auth import VALID_ROLES, authenticate_user, register_user, verify_token
from src.config import get_settings
from src.ingestion.pipeline import chunk_documents, load_single_file
from src.logging_utils import setup_logging

settings = get_settings()
logger = setup_logging(settings.log_level)

app = FastAPI(title="MediAssist AI Backend", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("./data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
RECENT_EVALS: List[Dict[str, Any]] = []


class RegisterRequest(BaseModel):
    full_name: str
    email: str
    password: str
    role: str = "Doctor"


class LoginRequest(BaseModel):
    email: str
    password: str


class ChatRequest(BaseModel):
    query: str
    patient_id: Optional[str] = None
    uploaded_image_path: Optional[str] = None


@app.get("/health")
def health_check() -> Dict[str, str]:
    return {"status": "healthy", "service": settings.app_name, "env": settings.app_env}


@app.post("/auth/register")
def register(req: RegisterRequest) -> Dict[str, Any]:
    try:
        return register_user(req.full_name, req.email, req.password, req.role)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/auth/login")
def login(req: LoginRequest) -> Dict[str, Any]:
    try:
        return authenticate_user(req.email, req.password)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc))


@app.get("/auth/me")
def get_me(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    user = verify_token(authorization.split(" ", 1)[1].strip())
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return {"user": user, "valid_roles": VALID_ROLES}


@app.post("/upload/pdf")
async def upload_document(file: UploadFile = File(...)) -> Dict[str, Any]:
    """Upload a PDF/DOCX/TXT hospital document and immediately index it into the RAG vector store."""
    dest = UPLOAD_DIR / file.filename
    with dest.open("wb") as buf:
        shutil.copyfileobj(file.file, buf)

    docs = load_single_file(dest)
    if not docs:
        raise HTTPException(status_code=400, detail="Unsupported or empty document.")
    chunks = chunk_documents(docs, settings.chunk_size, settings.chunk_overlap)
    indexed = get_retriever().index_documents(chunks)
    return {"filename": file.filename, "chunks_indexed": indexed, "category": docs[0].metadata.get("category")}


@app.post("/upload/image")
async def upload_image(file: UploadFile = File(...)) -> Dict[str, str]:
    """Upload a prescription or lab report image for the Multimodal Agent."""
    dest = UPLOAD_DIR / file.filename
    with dest.open("wb") as buf:
        shutil.copyfileobj(file.file, buf)
    return {"filename": file.filename, "image_path": str(dest)}


@app.post("/chat")
def chat(req: ChatRequest) -> Dict[str, Any]:
    """Run the full 6-agent LangGraph pipeline and return answer + traces + evaluation metrics."""
    result = mediassist_workflow.invoke(
        {
            "user_query": req.query,
            "patient_id": req.patient_id,
            "uploaded_image_path": req.uploaded_image_path,
            "agent_trace": [],
            "timings_ms": {},
            "guardrail_flags": [],
        }
    )
    record = {
        "query": req.query,
        "answer": result.get("final_answer", ""),
        "evaluation": result.get("evaluation", {}),
        "agent_trace": result.get("agent_trace", []),
        "timings_ms": result.get("timings_ms", {}),
        "rag_results": result.get("rag_results", []),
        "mcp_results": result.get("mcp_results", []),
        "vision_output": result.get("vision_output", {}),
        "guardrail_flags": result.get("guardrail_flags", []),
    }
    RECENT_EVALS.append(record)
    return record


@app.post("/chat/stream")
def chat_stream(req: ChatRequest):
    """Server-Sent Events endpoint streaming each LangGraph node update to Streamlit."""
    def event_generator():
        initial_state = {
            "user_query": req.query,
            "patient_id": req.patient_id,
            "uploaded_image_path": req.uploaded_image_path,
            "agent_trace": [],
            "timings_ms": {},
            "guardrail_flags": [],
        }
        for step_update in mediassist_workflow.stream(initial_state):
            yield f"data: {json.dumps(step_update, default=str)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get("/metrics")
def get_metrics() -> Dict[str, Any]:
    """Return recent evaluation metrics and latency history for the Evaluation Dashboard."""
    return {"total_runs": len(RECENT_EVALS), "runs": RECENT_EVALS[-20:]}
