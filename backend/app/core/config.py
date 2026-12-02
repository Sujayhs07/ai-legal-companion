"""
Application Configuration & Environment Settings.

What: Loads environment variables (`.env`), resolves storage directories (`uploads/`,
      `reports/`, `sample_documents/`), and manages the JWT signing secret.
Why: Centralizes all tunable parameters in a typed Pydantic Settings object so
     services never hardcode paths, secrets, or model names.
Used by: `main.py`, `database.py`, `security.py`, `ai_engine.py`, `extractor.py`, `documents.py`, `reports.py`.
"""

import os
import secrets
from pathlib import Path
from pydantic_settings import BaseSettings

# Points to `backend/` regardless of the working directory Uvicorn is launched from
BASE_DIR = Path(__file__).resolve().parent.parent.parent


def _load_or_create_secret_key() -> str:
    """
    Returns SECRET_KEY from environment or persists a local dev key in `.lexora_secret`.
    Why: Prevents `--reload` restarts from regenerating a new key and logging users out.
    """
    env_key = os.getenv("SECRET_KEY")
    if env_key:
        return env_key
    secret_file = BASE_DIR / ".lexora_secret"
    if secret_file.exists():
        stored = secret_file.read_text(encoding="utf-8").strip()
        if stored:
            return stored
    generated = secrets.token_urlsafe(32)
    try:
        secret_file.write_text(generated, encoding="utf-8")
    except OSError:
        pass
    return generated


class Settings(BaseSettings):
    """Typed runtime configuration loaded from environment variables and `.env`."""
    PROJECT_NAME: str = "LEXORA"
    VERSION: str = "1.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = _load_or_create_secret_key()
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    ALGORITHM: str = "HS256"
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/lexora.db")
    
    # Storage
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    REPORTS_DIR: Path = BASE_DIR / "reports"
    SAMPLE_DIR: Path = BASE_DIR / "sample_documents"
    
    # AI & LLM
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    DEFAULT_LLM_MODEL: str = os.getenv("DEFAULT_LLM_MODEL", "gemini-2.5-flash")
    
    # Supported Languages
    SUPPORTED_LANGUAGES: list[str] = ["en", "kn", "hi"]
    
    # CORS
    BACKEND_CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()

# Ensure directories exist
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
settings.SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
