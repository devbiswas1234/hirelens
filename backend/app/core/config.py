from functools import lru_cache
from pathlib import Path
from typing import List
import os

from dotenv import load_dotenv

# Load .env from hirelens/ or backend/ if present
BASE_DIR = Path(__file__).resolve().parents[3]  # hirelens/
BACKEND_DIR = Path(__file__).resolve().parents[2]  # hirelens/backend/
for env_candidate in (BASE_DIR / ".env", BACKEND_DIR / ".env"):
    if env_candidate.exists():
        load_dotenv(env_candidate)
        break


class Settings:
    """Application settings loaded from environment variables."""

    def __init__(self) -> None:
        self.APP_NAME: str = os.getenv("APP_NAME", "HireLens – AI Resume Intelligence Platform")
        self.APP_ENV: str = os.getenv("APP_ENV", "development")
        self.DEBUG: bool = os.getenv("DEBUG", "true").lower() in ("1", "true", "yes")

        self.DATABASE_URL: str = os.getenv(
            "DATABASE_URL",
            f"sqlite:///{(BACKEND_DIR / 'hirelens.db').as_posix()}",
        )

        self.JWT_SECRET_KEY: str = os.getenv(
            "JWT_SECRET_KEY",
            "hirelens-dev-secret-key-change-before-production-32chars",
        )
        self.JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
        self.ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
            os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440")
        )

        self.MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
        self.MAX_UPLOAD_SIZE_BYTES: int = self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

        upload_dir_raw = os.getenv("UPLOAD_DIR", str(BACKEND_DIR / "uploads"))
        self.UPLOAD_DIR: Path = Path(upload_dir_raw).resolve()
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

        self.EMBEDDING_MODEL_NAME: str = os.getenv("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")
        self.SPACY_MODEL_NAME: str = os.getenv("SPACY_MODEL_NAME", "en_core_web_sm")

        origins_raw = os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173",
        )
        self.CORS_ORIGINS: List[str] = [o.strip() for o in origins_raw.split(",") if o.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
