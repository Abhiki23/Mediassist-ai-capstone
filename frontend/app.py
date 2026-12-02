"""Streamlit Frontend: AI Chat, PDF Upload, Image Upload, and Evaluation & Trace Dashboard."""
import os
import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="MediAssist AI Copilot", page_icon="🏥", layout="wide")
st.title("MediAssist AI — Enterprise Healthcare Agentic Copilot")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_image_path" not in st.session_state:
    st.session_state.uploaded_image_path = None
if "last_result" not in st.session_state:
    st.session_state.last_result = None

with st.sidebar:
    st.header("Enterprise Controls")
    patient_id = st.text_input("Optional Patient ID (e.g., P10025)", value="")

    st.subheader("1. Upload Hospital PDF / DOCX")
    pdf_file = st.file_uploader("SOPs, Policies, Reports", type=["pdf", "docx", "txt"])
    if pdf_file and st.button("Index Document into RAG"):
        with st.spinner("Chunking & indexing into Vector DB..."):
            resp = requests.post(
                f"{BACKEND_URL}/upload/pdf",
                files={"file": (pdf_file.name, pdf_file.getvalue())},
                timeout=60,
            )
            if resp.ok:
                data = resp.json()
                st.success(f"Indexed {data['chunks_indexed']} chunks ({data['category']})")
            else:
                st.error(resp.text)

    st.subheader("2. Upload Prescription / Lab Image")
    img_file = st.file_uploader("Scanned Prescriptions or Lab Reports", type=["png", "jpg", "jpeg"])
    if img_file and st.button("Attach Image for Multimodal Agent"):
        resp = requests.post(
            f"{BACKEND_URL}/upload/image",
            files={"file": (img_file.name, img_file.getvalue())},
            timeout=30,
        )
        if resp.ok:
            st.session_state.uploaded_image_path = resp.json()["image_path"]
            st.success(f"Attached: {img_file.name}")
            st.image(img_file, caption="Uploaded Medical Image", use_container_width=True)
        else:
            st.error(resp.text)

tab_chat, tab_eval = st.tabs(["AI Chat Interface", "Evaluation & Observability Dashboard"])

with tab_chat:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_prompt = st.chat_input(
        "Ask about hospital SOPs, patient P10025 history, department admissions, or an uploaded prescription..."
    )
    if user_prompt:
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("Running LangGraph Multi-Agent Pipeline (Planner -> Vision -> RAG -> MCP -> Reasoning -> Judge)..."):
                payload = {
                    "query": user_prompt,
                    "patient_id": patient_id.strip() or None,
                    "uploaded_image_path": st.session_state.uploaded_image_path,
                }
                resp = requests.post(f"{BACKEND_URL}/chat", json=payload, timeout=120)
                if resp.ok:
                    result = resp.json()
                    st.session_state.last_result = result
                    answer = result.get("answer", "")
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                    st.session_state.uploaded_image_path = None
                else:
                    st.error(f"Backend error: {resp.text}")

with tab_eval:
    st.subheader("Live Agent Execution Flow, Retrieval Traces & LLM-as-a-Judge Metrics")
    res = st.session_state.last_result
    if not res:
        st.info("Run a query in the AI Chat Interface to inspect live traces and evaluation scores.")
    else:
        ev = res.get("evaluation", {})
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Faithfulness", f"{ev.get('faithfulness', 0):.2f}")
        c2.metric("Grounding Score", f"{ev.get('grounding_score', 0):.2f}")
        c3.metric("Relevance", f"{ev.get('response_relevance', 0):.2f}")
        c4.metric("Hallucination Risk", str(ev.get("hallucination_risk", "N/A")).upper())

        if ev.get("rationale"):
            st.caption(f"Judge Audit Rationale: {ev['rationale']}")

        col_left, col_right = st.columns(2)
        with col_left:
            st.markdown("#### Agent Execution Flow")
            for idx, step in enumerate(res.get("agent_trace", []), start=1):
                st.write(f"{idx}. {step}")
            st.markdown("#### Latency Breakdown (ms)")
            st.json(res.get("timings_ms", {}))

        with col_right:
            st.markdown("#### Retrieval Traces (RAG)")
            for hit in res.get("rag_results", []):
                st.markdown(f"- **{hit['citation']}** (score: `{hit['score']}`): {hit['content'][:180]}...")
            st.markdown("#### MCP PostgreSQL Tool Outputs")
            st.json(res.get("mcp_results", []))
