"""Router de catálogo de servicios del centro de atención."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.application.services.servicio_service import ServicioService
from app.domain.enums import RolUsuario
from app.domain.models import Usuario
from app.domain.schemas import (
    ServicioCreateRequest,
    ServicioResponse,
    ServicioUpdateRequest,
)
from app.infrastructure.database import get_db
from app.presentation import require_roles

router = APIRouter(prefix="/api/v1/servicios", tags=["Servicios"])


@router.get(
    "",
    response_model=list[ServicioResponse],
    summary="Listar servicios disponibles",
)
def list_servicios(
    solo_activos: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> list[ServicioResponse]:
    servicios = ServicioService(db).list_servicios(solo_activos=solo_activos)
    return [ServicioResponse.model_validate(s) for s in servicios]


@router.get(
    "/{servicio_id}",
    response_model=ServicioResponse,
    summary="Obtener detalle de un servicio",
)
def get_servicio(
    servicio_id: int,
    db: Session = Depends(get_db),
) -> ServicioResponse:
    servicio = ServicioService(db).get_servicio(servicio_id)
    return ServicioResponse.model_validate(servicio)


@router.post(
    "",
    response_model=ServicioResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo servicio (solo admin)",
)
def create_servicio(
    payload: ServicioCreateRequest,
    _current_user: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> ServicioResponse:
    servicio = ServicioService(db).create_servicio(payload)
    return ServicioResponse.model_validate(servicio)


@router.patch(
    "/{servicio_id}",
    response_model=ServicioResponse,
    summary="Actualizar servicio (solo admin)",
)
def update_servicio(
    servicio_id: int,
    payload: ServicioUpdateRequest,
    _current_user: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> ServicioResponse:
    servicio = ServicioService(db).update_servicio(servicio_id, payload)
    return ServicioResponse.model_validate(servicio)


@router.delete(
    "/{servicio_id}",
    response_model=ServicioResponse,
    summary="Desactivar servicio (soft delete, solo admin)",
)
def deactivate_servicio(
    servicio_id: int,
    _current_user: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> ServicioResponse:
    servicio = ServicioService(db).deactivate_servicio(servicio_id)
    return ServicioResponse.model_validate(servicio)
