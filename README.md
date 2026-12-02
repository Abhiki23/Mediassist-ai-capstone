# MediAssist AI — Enterprise Healthcare Agentic AI Copilot

Complete reference implementation for the **MediAssist AI Capstone Project** covering all 9 BRD modules, now including **both** your wired **Google Stitch Desktop Web UI** (`http://localhost:3000`) and the BRD-required **Streamlit UI** (`http://localhost:8501`).

## Quickstart (Local Docker Compose)

1. Copy environment template and add your API key:
   ```bash
   cp .env.example .env
   ```
2. Place the institute-provided hospital PDFs/DOCX/TXT files into `data/documents/`.
3. Start all services (PostgreSQL, MCP Server, FastAPI Backend, Google Stitch UI, and Streamlit UI):
   ```bash
   docker compose up --build
   ```
4. Ingest hospital documents into the vector database:
   ```bash
   docker compose exec backend python -m scripts.run_ingestion
   ```
5. Open your apps:
   - **Google Stitch Clinical UI:** `http://localhost:3000`
   - **Streamlit Backup UI (BRD requirement):** `http://localhost:8501`
   - **FastAPI Interactive Docs:** `http://localhost:8000/docs`

## Running Edge-Case Tests
```bash
pytest tests/test_edge_cases.py -v
```

## Deploying to Azure Container Apps
```bash
export OPENAI_API_KEY="your-key"
export PG_HOST="your-institute-pg-host"
export PG_DATABASE="your-db"
export PG_USER="your-user"
export PG_PASSWORD="your-password"
bash scripts/deploy_azure.sh
```
