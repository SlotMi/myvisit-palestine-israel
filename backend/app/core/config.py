"""Core application configuration."""

from pathlib import Path
from cryptography.fernet import Fernet
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def _load_or_create_key() -> str:
    key_file = DATA_DIR / ".fernet.key"
    if key_file.exists():
        return key_file.read_text(encoding="utf-8").strip()
    key = Fernet.generate_key().decode("utf-8")
    key_file.write_text(key, encoding="utf-8")
    return key


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "PermitFlow — Appointments & Crossing Permits"
    API_V1_PREFIX: str = "/api/v1"
    DATABASE_URL: str = f"sqlite+aiosqlite:///{(DATA_DIR / 'app.db').as_posix()}"
    ENCRYPTION_KEY: str = _load_or_create_key()
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""
    DEFAULT_POLL_INTERVAL_SECONDS: int = 30
    DEFAULT_IP_ROTATE_MINUTES: int = 15


settings = Settings()
