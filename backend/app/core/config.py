"""Configuración centralizada de la aplicación TurnoFlow."""

from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_SQLITE_URL = "sqlite:///./turnoflow_local.db"


def normalize_database_url(raw_url: str | None) -> str:
    """Normaliza DATABASE_URL para SQLAlchemy 2.0 + psycopg3 o aplica fallback a SQLite."""
    if raw_url is None:
        return DEFAULT_SQLITE_URL

    cleaned = raw_url.strip()
    if not cleaned:
        return DEFAULT_SQLITE_URL

    if cleaned.startswith("postgres://"):
        return "postgresql+psycopg://" + cleaned[len("postgres://") :]

    if cleaned.startswith("postgresql://"):
        return "postgresql+psycopg://" + cleaned[len("postgresql://") :]

    return cleaned


class Settings(BaseSettings):
    """Parámetros de configuración cargados desde variables de entorno o archivo .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "TurnoFlow API"
    APP_VERSION: str = "0.1.0"
    APP_ENV: str = "development"
    DATABASE_URL: str | None = None
    SECRET_KEY: str = "turnoflow-dev-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    CORS_ORIGINS: str = "*"

    @property
    def normalized_database_url(self) -> str:
        """Retorna la URL de base de datos normalizada para el motor SQLAlchemy."""
        return normalize_database_url(self.DATABASE_URL)

    @property
    def cors_origins_list(self) -> list[str]:
        """Convierte CORS_ORIGINS en una lista de orígenes permitidos."""
        raw = (self.CORS_ORIGINS or "*").strip()
        if not raw or raw == "*":
            return ["*"]
        origins = [item.strip() for item in raw.split(",") if item.strip()]
        return origins or ["*"]


settings = Settings()
