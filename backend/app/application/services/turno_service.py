"""Casos de uso y máquina de estados para la gestión de turnos."""

from collections.abc import Callable
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.application import (
    BusinessRuleError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
)
from app.domain.enums import EstadoTurno, RolUsuario
from app.domain.models import Turno, Usuario
from app.domain.schemas import TurnoCreateRequest, TurnoEstadoUpdateRequest
from app.infrastructure.repositories.servicio_repository import ServicioRepository
from app.infrastructure.repositories.turno_repository import TurnoRepository
from app.infrastructure.repositories.usuario_repository import UsuarioRepository

ALLOWED_TRANSITIONS: dict[EstadoTurno, set[EstadoTurno]] = {
    EstadoTurno.PENDIENTE: {
        EstadoTurno.EN_ATENCION,
        EstadoTurno.CANCELADO,
        EstadoTurno.NO_PRESENTADO,
    },
    EstadoTurno.EN_ATENCION: {
        EstadoTurno.ATENDIDO,
        EstadoTurno.CANCELADO,
        EstadoTurno.NO_PRESENTADO,
    },
    EstadoTurno.ATENDIDO: set(),
    EstadoTurno.CANCELADO: set(),
    EstadoTurno.NO_PRESENTADO: set(),
}

TERMINAL_STATES = {
    EstadoTurno.ATENDIDO,
    EstadoTurno.CANCELADO,
    EstadoTurno.NO_PRESENTADO,
}


def _normalize_slot_datetime(dt: datetime | None) -> datetime:
    if dt is None:
        return datetime.now(timezone.utc).replace(microsecond=0)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc, microsecond=0)
    return dt.astimezone(timezone.utc).replace(microsecond=0)


class TurnoService:
    """Orquesta creación, cola prioritaria y transiciones válidas de turnos."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.turno_repo = TurnoRepository(db)
        self.servicio_repo = ServicioRepository(db)
        self.usuario_repo = UsuarioRepository(db)

    def _persist_or_conflict(self, operation: Callable[[], Turno]) -> Turno:
        try:
            return operation()
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Conflicto de horario o código de turno duplicado. Intenta nuevamente.",
            ) from exc

    def create_turno(self, data: TurnoCreateRequest, current_user: Usuario) -> Turno:
        target_user_id = current_user.id
        if data.usuario_id is not None and data.usuario_id != current_user.id:
            if current_user.rol not in (RolUsuario.OPERARIO, RolUsuario.ADMIN):
                raise ForbiddenError(
                    "Un cliente solo puede solicitar turnos a nombre propio."
                )
            target_user = self.usuario_repo.get_by_id(data.usuario_id)
            if not target_user:
                raise NotFoundError(f"Usuario con id {data.usuario_id} no encontrado.")
            if not target_user.activo:
                raise BusinessRuleError("No se pueden crear turnos para usuarios inactivos.")
            target_user_id = target_user.id

        servicio = self.servicio_repo.get_by_id(data.servicio_id)
        if not servicio:
            raise NotFoundError(f"Servicio con id {data.servicio_id} no encontrado.")
        if not servicio.activo:
            raise BusinessRuleError(
                f"El servicio '{servicio.nombre}' no se encuentra activo."
            )

        fecha_slot = _normalize_slot_datetime(data.fecha_programada)

        if data.operario_id is not None:
            operario = self.usuario_repo.get_by_id(data.operario_id)
            if not operario:
                raise NotFoundError(f"Operario con id {data.operario_id} no encontrado.")
            if not operario.activo or operario.rol != RolUsuario.OPERARIO:
                raise BusinessRuleError(
                    "El usuario seleccionado no es un operario activo."
                )
            if self.turno_repo.has_operario_slot_conflict(
                operario_id=operario.id,
                fecha_programada=fecha_slot,
            ):
                raise ConflictError(
                    "El operario ya tiene un turno asignado en esa fecha y hora."
                )

        if self.turno_repo.has_active_turno_for_user_and_service(
            usuario_id=target_user_id,
            servicio_id=servicio.id,
        ):
            raise ConflictError(
                "El usuario ya tiene un turno activo para este servicio."
            )

        next_seq = self.turno_repo.get_next_sequence_for_service(servicio.codigo)
        codigo_turno = f"{servicio.codigo}-{next_seq:03d}"

        turno = Turno(
            codigo_turno=codigo_turno,
            usuario_id=target_user_id,
            servicio_id=servicio.id,
            operario_id=data.operario_id,
            estado=EstadoTurno.PENDIENTE,
            prioridad=data.prioridad,
            fecha_programada=fecha_slot,
            observaciones=data.observaciones.strip() if data.observaciones else None,
        )
        return self._persist_or_conflict(lambda: self.turno_repo.create(turno))

    def list_turnos(
        self,
        current_user: Usuario,
        servicio_id: int | None = None,
        estado: EstadoTurno | None = None,
    ) -> list[Turno]:
        usuario_filter = (
            current_user.id if current_user.rol == RolUsuario.CLIENTE else None
        )
        return self.turno_repo.list_filtered(
            usuario_id=usuario_filter,
            servicio_id=servicio_id,
            estado=estado,
        )

    def get_turno(self, turno_id: int, current_user: Usuario) -> Turno:
        turno = self.turno_repo.get_by_id(turno_id)
        if not turno:
            raise NotFoundError(f"Turno con id {turno_id} no encontrado.")

        if (
            current_user.rol == RolUsuario.CLIENTE
            and turno.usuario_id != current_user.id
        ):
            raise ForbiddenError("No tiene permisos para consultar turnos de otro usuario.")

        return turno

    def get_cola_publica(self, servicio_id: int | None = None) -> list[Turno]:
        return self.turno_repo.list_cola_publica(servicio_id=servicio_id)

    def llamar_siguiente_turno(
        self,
        current_user: Usuario,
        servicio_id: int | None = None,
        observaciones: str | None = None,
    ) -> Turno:
        if current_user.rol not in (RolUsuario.OPERARIO, RolUsuario.ADMIN):
            raise ForbiddenError(
                "Solo operarios o administradores pueden llamar el siguiente turno."
            )

        if servicio_id is not None:
            servicio = self.servicio_repo.get_by_id(servicio_id)
            if not servicio:
                raise NotFoundError(f"Servicio con id {servicio_id} no encontrado.")

        siguiente = self.turno_repo.get_next_pending_in_queue(servicio_id=servicio_id)
        if not siguiente:
            raise NotFoundError("No hay turnos pendientes en la cola.")

        siguiente.estado = EstadoTurno.EN_ATENCION
        siguiente.operario_id = current_user.id
        siguiente.llamado_en = datetime.now(timezone.utc)
        if observaciones is not None:
            siguiente.observaciones = observaciones.strip()

        return self._persist_or_conflict(lambda: self.turno_repo.update(siguiente))

    def update_estado_turno(
        self,
        turno_id: int,
        data: TurnoEstadoUpdateRequest,
        current_user: Usuario,
    ) -> Turno:
        turno = self.turno_repo.get_by_id(turno_id)
        if not turno:
            raise NotFoundError(f"Turno con id {turno_id} no encontrado.")

        if current_user.rol == RolUsuario.CLIENTE:
            if turno.usuario_id != current_user.id:
                raise ForbiddenError(
                    "No tiene permisos para modificar turnos de otro usuario."
                )
            if data.estado != EstadoTurno.CANCELADO:
                raise ForbiddenError(
                    "Un cliente solo puede cancelar su propio turno pendiente."
                )
            if turno.estado != EstadoTurno.PENDIENTE:
                raise BusinessRuleError(
                    "Solo se pueden cancelar turnos que aún estén en estado pendiente."
                )

        allowed = ALLOWED_TRANSITIONS.get(turno.estado, set())
        if data.estado not in allowed:
            raise BusinessRuleError(
                f"Transición de estado no permitida: {turno.estado.value} -> {data.estado.value}."
            )

        now = datetime.now(timezone.utc)
        turno.estado = data.estado

        if data.estado == EstadoTurno.EN_ATENCION:
            if turno.llamado_en is None:
                turno.llamado_en = now
            if current_user.rol in (RolUsuario.OPERARIO, RolUsuario.ADMIN):
                turno.operario_id = current_user.id

        if data.estado in TERMINAL_STATES:
            turno.finalizado_en = now
            if (
                current_user.rol in (RolUsuario.OPERARIO, RolUsuario.ADMIN)
                and turno.operario_id is None
            ):
                turno.operario_id = current_user.id

        if data.observaciones is not None:
            turno.observaciones = data.observaciones.strip()

        return self._persist_or_conflict(lambda: self.turno_repo.update(turno))
