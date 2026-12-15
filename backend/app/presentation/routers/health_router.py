"""Router de verificación de salud del servicio y base de datos."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.domain.schemas import HealthResponse
from app.infrastructure.database import check_db_connection, get_db

router = APIRouter(tags=["Salud"])


def _build_health(db: Session) -> HealthResponse:
    db_status = "ok"
    overall_status = "ok"
    try:
        check_db_connection(db)
    except Exception:
        db_status = "error"
        overall_status = "degraded"

    return HealthResponse(
        status=overall_status,
        service=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        database=db_status,
    )


@router.get("/health", response_model=HealthResponse, summary="Estado del servicio")
def health_check(db: Session = Depends(get_db)) -> HealthResponse:
    return _build_health(db)


@router.get(
    "/api/v1/health",
    response_model=HealthResponse,
    summary="Estado del servicio (API v1)",
)
def api_health_check(db: Session = Depends(get_db)) -> HealthResponse:
    return _build_health(db)
