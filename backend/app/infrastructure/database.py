"""Configuración del motor SQLAlchemy 2.0, sesiones y ciclo de vida de la BD."""

from collections.abc import Generator
from typing import Any

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    """Clase base declarativa para las entidades ORM de TurnoFlow."""


def build_engine(database_url: str | None = None):
    """Construye un motor SQLAlchemy adaptado a PostgreSQL o SQLite local."""
    url = database_url or settings.normalized_database_url
    is_sqlite = url.startswith("sqlite")

    engine_kwargs: dict[str, Any] = {
        "future": True,
    }
    if is_sqlite:
        engine_kwargs["connect_args"] = {"check_same_thread": False}
    else:
        engine_kwargs["pool_pre_ping"] = True

    created_engine = create_engine(url, **engine_kwargs)

    if is_sqlite:
        @event.listens_for(created_engine, "connect")
        def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return created_engine


engine = build_engine()
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Dependencia FastAPI que provee una sesión de base de datos por petición."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Registra los modelos ORM y crea tablas faltantes en entornos locales/SQLite."""
    from app.domain import models  # noqa: F401

    Base.metadata.create_all(bind=engine)


def check_db_connection(db: Session) -> bool:
    """Verifica conectividad básica con el motor de base de datos."""
    db.execute(text("SELECT 1"))
    return True
