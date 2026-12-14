from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


# Project Root = two levels up from this file (app/config.py -> RAG-agent/)
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    # Tell pydantic-settings where .env file lives; ignore unknown variables in it
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    
    # -- Secrets --
    # SecretStr hides the value when printed/logged: shows '********'
    anthropic_api_key: SecretStr

    # ---Claude ---
    claude_model: str = "claude-opus-5-5"

    # --- Embeddings ---
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # --- Paths ---
    pdf_dir: Path = BASE_DIR / "data" / "pdfs"
    chroma_dir: Path = BASE_DIR / "chroma_db"
    collection_name: str = "business_docs"
    
    # --- Chunking & retrieval (we'll tune these in Steps 3–4) ---
    chunk_size: int = 1000
    chunk_overlap: int = 150
    retrieval_k: int = 4
    

# One shared instance — everyone does: from app.config import settings
settings = Settings()

