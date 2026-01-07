from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # LLM Configuration
    ollama_base_url: str = "http://localhost:11434"
    reasoning_model: str = "deepseek-r1:1.5b"
    agent_model: str = "llama3.2:3b"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Vector Store
    chroma_persist_directory: str = "./chroma_db"

    # Document Loading
    documents_directory: str = "./documents"
    auto_load_documents: bool = True
    supported_extensions: list[str] = [".txt", ".md", ".pdf", ".json", ".csv"]
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True

    # Optional API Keys
    openai_api_key: Optional[str] = None

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
