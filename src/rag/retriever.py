"""Module 2: Enterprise RAG Pipeline with ChromaDB/FAISS, Hybrid Retrieval & Citation Grounding."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from src.config import get_settings

logger = logging.getLogger("mediassist.rag")


class EnterpriseRAGRetriever:
    """Supports ChromaDB or FAISS vector search + BM25 lexical hybrid re-ranking + metadata filtering."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.embeddings = HuggingFaceEmbeddings(model_name=self.settings.embedding_model)
        self.store_dir = Path(self.settings.vector_store_dir)
        self.store_dir.mkdir(parents=True, exist_ok=True)
        self.vectorstore = None
        self._corpus_cache: List[Document] = []
        self._load_existing_store()

    def _load_existing_store(self) -> None:
        if self.settings.vector_store_type == "chroma":
            from langchain_chroma import Chroma

            self.vectorstore = Chroma(
                collection_name="mediassist_docs",
                embedding_function=self.embeddings,
                persist_directory=str(self.store_dir / "chroma"),
            )
        else:
            from langchain_community.vectorstores import FAISS

            faiss_path = self.store_dir / "faiss"
            if (faiss_path / "index.faiss").exists():
                self.vectorstore = FAISS.load_local(
                    str(faiss_path), self.embeddings, allow_dangerous_deserialization=True
                )

    def index_documents(self, chunks: List[Document]) -> int:
        """Index chunked documents into ChromaDB or FAISS."""
        if not chunks:
            return 0
        self._corpus_cache.extend(chunks)

        if self.settings.vector_store_type == "chroma":
            self.vectorstore.add_documents(chunks)
        else:
            from langchain_community.vectorstores import FAISS

            faiss_path = self.store_dir / "faiss"
            if self.vectorstore is None:
                self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
            else:
                self.vectorstore.add_documents(chunks)
            self.vectorstore.save_local(str(faiss_path))

        logger.info("Indexed %d chunks into %s", len(chunks), self.settings.vector_store_type)
        return len(chunks)

    def hybrid_retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        category_filter: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Run dense vector search + lexical overlap scoring (hybrid) and return cited passages."""
        k = top_k or self.settings.top_k_retrieval
        if self.vectorstore is None:
            return []

        search_kwargs: Dict[str, Any] = {}
        if category_filter and self.settings.vector_store_type == "chroma":
            search_kwargs["filter"] = {"category": category_filter}

        try:
            dense_hits = self.vectorstore.similarity_search_with_relevance_scores(
                query, k=k * 2, **search_kwargs
            )
        except Exception as exc:
            logger.warning("Vector search fallback due to: %s", exc)
            docs = self.vectorstore.similarity_search(query, k=k * 2)
            dense_hits = [(d, 0.75) for d in docs]

        # Lexical keyword boost (lightweight BM25-style overlap) for hybrid retrieval
        query_terms = {w.lower().strip(".,?!") for w in query.split() if len(w) > 2}
        scored: List[Dict[str, Any]] = []
        for doc, dense_score in dense_hits:
            if category_filter and doc.metadata.get("category") != category_filter:
                continue
            doc_terms = {w.lower().strip(".,?!") for w in doc.page_content.split()}
            lexical_overlap = len(query_terms & doc_terms) / max(len(query_terms), 1)
            hybrid_score = round(0.75 * float(dense_score) + 0.25 * lexical_overlap, 4)
            scored.append(
                {
                    "content": doc.page_content,
                    "source": doc.metadata.get("source", "unknown"),
                    "page": doc.metadata.get("page", 1),
                    "category": doc.metadata.get("category", "general"),
                    "chunk_id": doc.metadata.get("chunk_id", ""),
                    "score": hybrid_score,
                    "citation": f"[{doc.metadata.get('source', 'doc')}, p.{doc.metadata.get('page', 1)}]",
                }
            )

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:k]
