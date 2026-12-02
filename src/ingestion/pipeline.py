"""Module 1: Data Ingestion Pipeline for PDF, DOCX, and TXT healthcare documents."""
from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Dict, List, Optional

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger("mediassist.ingestion")

DOC_TYPE_KEYWORDS = {
    "sop": ["sop", "standard operating", "procedure"],
    "insurance_policy": ["insurance", "claim", "coverage", "policy"],
    "compliance": ["compliance", "hipaa", "nabh", "audit", "regulation"],
    "clinical_workflow": ["clinical", "triage", "escalation", "workflow"],
    "discharge_summary": ["discharge", "follow-up", "patient care"],
}


def infer_doc_category(filename: str, sample_text: str) -> str:
    combined = f"{filename.lower()} {sample_text[:500].lower()}"
    for category, keywords in DOC_TYPE_KEYWORDS.items():
        if any(kw in combined for kw in keywords):
            return category
    return "general_hospital_doc"


def load_single_file(file_path: Path) -> List[Document]:
    """Load a PDF, DOCX, or TXT file into LangChain Documents with rich metadata."""
    ext = file_path.suffix.lower()
    raw_docs: List[Document] = []

    if ext == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(file_path))
        for page_idx, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                raw_docs.append(
                    Document(
                        page_content=text,
                        metadata={"source": file_path.name, "page": page_idx, "file_type": "pdf"},
                    )
                )
    elif ext == ".docx":
        import docx

        doc = docx.Document(str(file_path))
        full_text = "\n".join(p.text.strip() for p in doc.paragraphs if p.text.strip())
        if full_text:
            raw_docs.append(
                Document(
                    page_content=full_text,
                    metadata={"source": file_path.name, "page": 1, "file_type": "docx"},
                )
            )
    elif ext == ".txt":
        text = file_path.read_text(encoding="utf-8", errors="ignore").strip()
        if text:
            raw_docs.append(
                Document(
                    page_content=text,
                    metadata={"source": file_path.name, "page": 1, "file_type": "txt"},
                )
            )
    else:
        logger.warning("Skipping unsupported file format: %s", file_path.name)
        return []

    sample = raw_docs[0].page_content if raw_docs else ""
    category = infer_doc_category(file_path.name, sample)
    for d in raw_docs:
        d.metadata["category"] = category
    return raw_docs


def chunk_documents(
    docs: List[Document], chunk_size: int = 800, chunk_overlap: int = 150
) -> List[Document]:
    """Split documents into overlapping chunks and attach deterministic chunk IDs."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    for idx, chunk in enumerate(chunks):
        digest = hashlib.md5(
            f"{chunk.metadata.get('source')}:{chunk.metadata.get('page')}:{idx}".encode("utf-8")
        ).hexdigest()[:10]
        chunk.metadata["chunk_id"] = f"{chunk.metadata.get('source', 'doc')}_p{chunk.metadata.get('page', 1)}_{digest}"
    return chunks


def ingest_directory(
    docs_dir: str,
    chunk_size: int = 800,
    chunk_overlap: int = 150,
    extra_metadata: Optional[Dict[str, str]] = None,
) -> List[Document]:
    """Recursively load and chunk all PDF, DOCX, and TXT files in a directory."""
    root = Path(docs_dir)
    if not root.exists():
        logger.warning("Documents directory %s does not exist.", docs_dir)
        return []

    all_docs: List[Document] = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".pdf", ".docx", ".txt"}:
            loaded = load_single_file(path)
            if extra_metadata:
                for d in loaded:
                    d.metadata.update(extra_metadata)
            all_docs.extend(loaded)

    chunks = chunk_documents(all_docs, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    logger.info("Ingested %d pages/files into %d chunks from %s", len(all_docs), len(chunks), docs_dir)
    return chunks
