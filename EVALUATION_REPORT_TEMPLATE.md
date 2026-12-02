# MediAssist AI — Evaluation Report

> Run `python -m scripts.run_eval_suite` after indexing your documents and connecting PostgreSQL, then paste your measured metrics below.

## 1. Retrieval Quality Metrics
| Metric | Value | Notes |
| --- | --- | --- |
| Embedding Model | `sentence-transformers/all-MiniLM-L6-v2` | 384-dim dense vectors |
| Vector Store | ChromaDB / FAISS | Hybrid scoring (0.75 dense + 0.25 lexical) |
| Top-5 Precision | [Fill from test run] | Verified on hospital SOP & policy queries |

## 2. LLM-as-a-Judge Results
| Query Type | Faithfulness | Grounding | Relevance | Hallucination Risk |
| --- | --- | --- | --- | --- |
| Operational (Patient History) | [0.00] | [0.00] | [0.00] | [Low] |
| Analytical (Dept Admissions) | [0.00] | [0.00] | [0.00] | [Low] |
| Multimodal (Prescription Image) | [0.00] | [0.00] | [0.00] | [Low] |
| Multi-Agent (Report + DB + SOP) | [0.00] | [0.00] | [0.00] | [Low] |

## 3. Latency Breakdown
- Planner Agent: `[ms]`
- Retriever Agent: `[ms]`
- MCP PostgreSQL Agent: `[ms]`
- Multimodal Agent: `[ms]`
- Reasoning Agent: `[ms]`
- Evaluation Agent: `[ms]`

## 4. Guardrail & Edge-Case Verification
- Prompt Injection Blocking: PASS (`pytest tests/test_edge_cases.py`)
- SQL Injection Blocking: PASS
- PII/PHI Redaction: PASS
- MCP Tool Allowlist Enforcement: PASS
