# Problem Statement, Project Overview & Objective — MediAssist AI

## 1. Problem Statement
Modern multi-branch hospital networks manage massive volumes of critical clinical and operational data across disconnected silos:
- **Unstructured Documents:** Hospital SOPs, clinical workflow PDFs, insurance policies, compliance guidelines, discharge summaries, and escalation manuals.
- **Multimodal Clinical Artifacts:** Scanned handwritten prescriptions, diagnostic imaging reports, and lab report screenshots.
- **Structured Enterprise Records:** ~1.1 million operational records stored across 10 relational PostgreSQL tables (Patients, Admissions, Appointments, Doctors, Departments, Billing, Lab Results, Prescriptions, Insurance Policies, and Hospital Branches).

Because these systems lack a unified, intelligent interface, doctors, hospital administrators, front-desk staff, insurance teams, and clinical operations teams spend excessive time manually cross-referencing PDFs, images, and database screens. Direct LLM access to hospital databases also introduces severe security risks—including SQL injection, prompt injection, unauthorized data modification, sensitive patient data (PII/PHI) exposure, and ungrounded clinical hallucinations.

## 2. Project Overview
**MediAssist AI** is an enterprise-grade **Healthcare Agentic AI Copilot** that unifies all three data modalities behind a single conversational platform. Instead of relying on a single monolithic prompt, MediAssist AI uses **LangGraph** to orchestrate six specialized AI agents (Planner, Multimodal, Retriever, MCP, Reasoning, and Evaluation) backed by **FastAPI** and a **Streamlit** interface. Crucially, AI agents never connect directly to PostgreSQL; all structured database access is isolated behind a standardized **Model Context Protocol (MCP) Server** exposing 13 read-only parameterized tools.

## 3. Project Objectives
1. **Unified Conversational Enterprise Search:** Enable natural-language queries across hospital SOPs, policies, and clinical guidelines using Hybrid RAG (ChromaDB/FAISS + Hugging Face embeddings + metadata filtering + inline citations).
2. **Secure Structured Data Integration via MCP:** Build an MCP Python SDK server acting as a secure, read-only tool layer over the 10-table enterprise PostgreSQL database to support both operational lookups and multi-branch analytics.
3. **Multimodal Medical Document Understanding:** Integrate vision-language models (BLIP / LLaVA) to extract medications, dosages, diagnoses, lab abnormalities, and dates from uploaded prescription and lab images.
4. **Multi-Agent Orchestration:** Coordinate task decomposition, retrieval, tool execution, synthesis, and validation using a modular LangGraph state machine.
5. **Enterprise Guardrails & LLM-as-a-Judge Observability:** Detect prompt/SQL injection, redact PII, flag unsafe medical directives, and score every response on faithfulness, grounding, relevance, hallucination risk, and per-agent latency.
6. **Production Cloud Deployment:** Containerize all services with Docker and Docker Compose and deploy the platform to **Azure Container Apps**.
