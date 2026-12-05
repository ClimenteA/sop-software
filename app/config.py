from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

DEVUSER = "admin"
DEVPASS = "secretpass"


class Settings(BaseSettings):
    """Application settings, read from the environment (or a .env file)."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    SECRET: str = DEVPASS
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 3000
    WORKERS: int = 1
    ALLOWED_ORIGINS: str = "*"
    LOG_LEVEL: str = "ERROR"
    LOG_RETENTION: str = "1 week"

    # Both the SQLite database and uploaded files live under DATA_PATH by default.
    DATA_PATH: Path = Path("data")
    STORAGE_PATH: Path | None = None
    # Optional full override, e.g. sqlite+aiosqlite:///./data/sop.db
    DATABASE_URL: str | None = None

    IS_MULTITENANT: bool = False
    DEMO_ACCOUNT: bool = False

    @property
    def storage_path(self) -> Path:
        return self.STORAGE_PATH or self.DATA_PATH / "storage"

    @property
    def database_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return f"sqlite+aiosqlite:///{self.DATA_PATH / 'sop.db'}"

    @property
    def allowed_origins(self) -> list[str]:
        return [origin for origin in self.ALLOWED_ORIGINS.split(" ") if origin]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
