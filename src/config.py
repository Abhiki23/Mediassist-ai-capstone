"""Centralized configuration for MediAssist AI using Pydantic Settings."""
from functools import lru_cache
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App Metadata
    app_name: str = "MediAssist AI"
    app_env: str = "development"
    log_level: str = "INFO"

    # LLM Configuration (OpenAI or Groq)
    llm_provider: Literal["openai", "groq"] = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    llm_temperature: float = 0.1

    # Embeddings & Vector Store (Module 1 & 2)
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    vector_store_type: Literal["chroma", "faiss"] = "chroma"
    vector_store_dir: str = "./data/vector_store"
    docs_dir: str = "./data/documents"
    chunk_size: int = 800
    chunk_overlap: int = 150
    top_k_retrieval: int = 5

    # PostgreSQL Connection (Used ONLY by MCP Server - Module 4)
    pg_host: str = "localhost"
    pg_port: int = 5432
    pg_database: str = "mediassist_db"
    pg_user: str = "postgres"
    pg_password: str = "postgres"
    pg_sslmode: str = "prefer"

    # MCP Server Transport (Module 4)
    mcp_transport: Literal["sse", "stdio"] = "sse"
    mcp_server_url: str = "http://mcp-server:8001/sse"
    mcp_server_host: str = "0.0.0.0"
    mcp_server_port: int = 8001

    # Multimodal Vision Settings (Module 5)
    vision_backend: Literal["blip", "llava_ollama", "openai_vision"] = "blip"
    blip_model_id: str = "Salesforce/blip-image-captioning-base"
    ollama_base_url: str = "http://localhost:11434"
    llava_model_name: str = "llava"

    # Backend & Frontend URLs
    backend_url: str = "http://backend:8000"
    enable_guardrails: bool = True
    enable_llm_judge: bool = True

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql://{self.pg_user}:{self.pg_password}"
            f"@{self.pg_host}:{self.pg_port}/{self.pg_database}?sslmode={self.pg_sslmode}"
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
