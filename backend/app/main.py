"""Punto de entrada principal de TurnoFlow API (FastAPI)."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.application import AppError
from app.core.config import settings
from app.infrastructure.database import init_db
from app.presentation.routers import (
    auth_router,
    health_router,
    servicios_router,
    turnos_router,
    usuarios_router,
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Inicializa la estructura de base de datos en arranque local o SQLite."""
    init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "API REST multiplataforma para la gestión de turnos y citas "
        "de un centro de servicios en Bogotá (Arquitectura en 4 capas)."
    ),
    lifespan=lifespan,
)

cors_origins = settings.cors_origins_list
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=(cors_origins != ["*"]),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
    """Traduce excepciones de negocio de la capa Application a respuestas HTTP."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},
    )


@app.get("/", tags=["Raíz"], summary="Información general de la API")
def root() -> dict[str, str]:
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health",
    }


app.include_router(health_router.router)
app.include_router(auth_router.router)
app.include_router(usuarios_router.router)
app.include_router(servicios_router.router)
app.include_router(turnos_router.router)
