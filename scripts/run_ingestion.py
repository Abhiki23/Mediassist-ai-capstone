"""CLI script to ingest all institute-provided PDF/DOCX/TXT documents into the Vector Store."""
from src.config import get_settings
from src.ingestion.pipeline import ingest_directory
from src.rag.retriever import EnterpriseRAGRetriever


def main() -> None:
    settings = get_settings()
    chunks = ingest_directory(
        docs_dir=settings.docs_dir,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    if not chunks:
        print(f"No documents found in {settings.docs_dir}. Place PDF/DOCX/TXT files there first.")
        return
    retriever = EnterpriseRAGRetriever()
    count = retriever.index_documents(chunks)
    print(f"Successfully indexed {count} chunks into {settings.vector_store_type} at {settings.vector_store_dir}")


if __name__ == "__main__":
    main()
