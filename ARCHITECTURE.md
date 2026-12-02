# MediAssist AI — Architecture Documentation

## 1. System Architecture
```
User -> Streamlit UI (:8501)
          |
          v
     FastAPI Backend (:8000)
          |
          v
  LangGraph Orchestrator
   ├── Planner Agent (Input Guardrails + Task Decomposition)
   ├── Multimodal Agent (BLIP / LLaVA Vision Extraction)
   ├── Retriever Agent (Hybrid Search: ChromaDB/FAISS + Lexical Boost)
   ├── MCP Agent ---> MCP Server (:8001, SSE) ---> PostgreSQL (10 Tables, Read-Only)
   ├── Reasoning Agent (Grounded Synthesis + Inline Citations)
   └── Evaluation Agent (Output Guardrails + LLM-as-a-Judge)
```

## 2. Core Security Principle: MCP Isolation
AI agents **never** hold database credentials or execute raw SQL. Only the dedicated `mediassist-mcp` container connects to PostgreSQL using a read-only session pool and parameterized queries across 13 whitelisted tools.

## 3. Azure Deployment Flow
1. Build 3 container images (`Dockerfile.mcp`, `Dockerfile.backend`, `Dockerfile.frontend`).
2. Push to Azure Container Registry (ACR).
3. Deploy `mediassist-mcp` with **internal ingress only** inside Azure Container Apps Environment.
4. Deploy `mediassist-backend` and `mediassist-frontend` with HTTPS external ingress.
