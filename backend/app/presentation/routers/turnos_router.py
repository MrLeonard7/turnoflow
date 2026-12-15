"""Router de gestión de turnos, cola prioritaria y tablero público."""

from fastapi import APIRouter, Body, Depends, Query, status
from sqlalchemy.orm import Session

from app.application.services.turno_service import TurnoService
from app.domain.enums import EstadoTurno, RolUsuario
from app.domain.models import Usuario
from app.domain.schemas import (
    TurnoColaItemResponse,
    TurnoCreateRequest,
    TurnoEstadoUpdateRequest,
    TurnoLlamarSiguienteRequest,
    TurnoResponse,
)
from app.infrastructure.database import get_db
from app.presentation import get_current_user, require_roles

router = APIRouter(prefix="/api/v1/turnos", tags=["Turnos"])


@router.get(
    "/cola",
    response_model=list[TurnoColaItemResponse],
    summary="Consultar tablero público de turnos en sala (sin PII)",
)
def get_cola_publica(
    servicio_id: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db),
) -> list[TurnoColaItemResponse]:
    cola = TurnoService(db).get_cola_publica(servicio_id=servicio_id)
    return [TurnoColaItemResponse.model_validate(item) for item in cola]


@router.post(
    "/llamar-siguiente",
    response_model=TurnoResponse,
    summary="Llamar el siguiente turno prioritario de la cola (operario/admin)",
)
def llamar_siguiente(
    payload: TurnoLlamarSiguienteRequest | None = Body(default=None),
    current_user: Usuario = Depends(
        require_roles(RolUsuario.OPERARIO, RolUsuario.ADMIN)
    ),
    db: Session = Depends(get_db),
) -> TurnoResponse:
    servicio_id = payload.servicio_id if payload else None
    observaciones = payload.observaciones if payload else None
    turno = TurnoService(db).llamar_siguiente_turno(
        current_user=current_user,
        servicio_id=servicio_id,
        observaciones=observaciones,
    )
    return TurnoResponse.model_validate(turno)


@router.post(
    "",
    response_model=TurnoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Solicitar o agendar un nuevo turno",
)
def create_turno(
    payload: TurnoCreateRequest,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TurnoResponse:
    turno = TurnoService(db).create_turno(payload, current_user)
    return TurnoResponse.model_validate(turno)


@router.get(
    "",
    response_model=list[TurnoResponse],
    summary="Listar turnos propios (cliente) o globales (operario/admin)",
)
def list_turnos(
    servicio_id: int | None = Query(default=None, ge=1),
    estado: EstadoTurno | None = Query(default=None),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[TurnoResponse]:
    turnos = TurnoService(db).list_turnos(
        current_user=current_user,
        servicio_id=servicio_id,
        estado=estado,
    )
    return [TurnoResponse.model_validate(t) for t in turnos]


@router.get(
    "/{turno_id}",
    response_model=TurnoResponse,
    summary="Consultar detalle de un turno",
)
def get_turno(
    turno_id: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TurnoResponse:
    turno = TurnoService(db).get_turno(turno_id, current_user)
    return TurnoResponse.model_validate(turno)


@router.patch(
    "/{turno_id}/estado",
    response_model=TurnoResponse,
    summary="Actualizar estado del turno según reglas de transición",
)
def update_estado_turno(
    turno_id: int,
    payload: TurnoEstadoUpdateRequest,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TurnoResponse:
    turno = TurnoService(db).update_estado_turno(turno_id, payload, current_user)
    return TurnoResponse.model_validate(turno)
