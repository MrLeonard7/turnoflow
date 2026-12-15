"""Repositorio de acceso a datos para la entidad Turno."""

from datetime import datetime

from sqlalchemy import case, select
from sqlalchemy.orm import Session, joinedload

from app.domain.enums import EstadoTurno, PrioridadTurno
from app.domain.models import Turno

ACTIVE_QUEUE_STATES = (EstadoTurno.PENDIENTE, EstadoTurno.EN_ATENCION)
RELEASED_SLOT_STATES = (EstadoTurno.CANCELADO, EstadoTurno.NO_PRESENTADO)


def _priority_rank_expression():
    return case(
        (Turno.prioridad == PrioridadTurno.URGENTE, 0),
        (Turno.prioridad == PrioridadTurno.PREFERENCIAL, 1),
        else_=2,
    )


class TurnoRepository:
    """Encapsula consultas de cola, prioridad y persistencia de turnos."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, turno_id: int) -> Turno | None:
        stmt = (
            select(Turno)
            .options(
                joinedload(Turno.servicio),
                joinedload(Turno.usuario),
                joinedload(Turno.operario),
            )
            .where(Turno.id == turno_id)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_codigo(self, codigo_turno: str) -> Turno | None:
        stmt = (
            select(Turno)
            .options(
                joinedload(Turno.servicio),
                joinedload(Turno.usuario),
                joinedload(Turno.operario),
            )
            .where(Turno.codigo_turno == codigo_turno.strip().upper())
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def list_filtered(
        self,
        usuario_id: int | None = None,
        servicio_id: int | None = None,
        estado: EstadoTurno | None = None,
    ) -> list[Turno]:
        stmt = (
            select(Turno)
            .options(
                joinedload(Turno.servicio),
                joinedload(Turno.usuario),
                joinedload(Turno.operario),
            )
            .order_by(
                _priority_rank_expression(),
                Turno.fecha_programada.asc(),
                Turno.id.asc(),
            )
        )
        if usuario_id is not None:
            stmt = stmt.where(Turno.usuario_id == usuario_id)
        if servicio_id is not None:
            stmt = stmt.where(Turno.servicio_id == servicio_id)
        if estado is not None:
            stmt = stmt.where(Turno.estado == estado)

        return list(self.db.execute(stmt).scalars().unique().all())

    def list_cola_publica(self, servicio_id: int | None = None) -> list[Turno]:
        estado_rank = case(
            (Turno.estado == EstadoTurno.EN_ATENCION, 0),
            else_=1,
        )
        stmt = (
            select(Turno)
            .options(joinedload(Turno.servicio))
            .where(Turno.estado.in_(ACTIVE_QUEUE_STATES))
            .order_by(
                estado_rank,
                _priority_rank_expression(),
                Turno.fecha_programada.asc(),
                Turno.id.asc(),
            )
        )
        if servicio_id is not None:
            stmt = stmt.where(Turno.servicio_id == servicio_id)
        return list(self.db.execute(stmt).scalars().unique().all())

    def get_next_pending_in_queue(self, servicio_id: int | None = None) -> Turno | None:
        stmt = (
            select(Turno)
            .options(
                joinedload(Turno.servicio),
                joinedload(Turno.usuario),
                joinedload(Turno.operario),
            )
            .where(Turno.estado == EstadoTurno.PENDIENTE)
            .order_by(
                _priority_rank_expression(),
                Turno.fecha_programada.asc(),
                Turno.id.asc(),
            )
            .limit(1)
        )
        if servicio_id is not None:
            stmt = stmt.where(Turno.servicio_id == servicio_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def has_active_turno_for_user_and_service(
        self,
        usuario_id: int,
        servicio_id: int,
    ) -> bool:
        stmt = (
            select(Turno.id)
            .where(
                Turno.usuario_id == usuario_id,
                Turno.servicio_id == servicio_id,
                Turno.estado.in_(ACTIVE_QUEUE_STATES),
            )
            .limit(1)
        )
        return self.db.execute(stmt).scalar_one_or_none() is not None

    def has_operario_slot_conflict(
        self,
        operario_id: int,
        fecha_programada: datetime,
    ) -> bool:
        stmt = (
            select(Turno.id)
            .where(
                Turno.operario_id == operario_id,
                Turno.fecha_programada == fecha_programada,
                Turno.estado.notin_(RELEASED_SLOT_STATES),
            )
            .limit(1)
        )
        return self.db.execute(stmt).scalar_one_or_none() is not None

    def get_next_sequence_for_service(self, codigo_servicio: str) -> int:
        prefix = f"{codigo_servicio.strip().upper()}-"
        stmt = select(Turno.codigo_turno).where(Turno.codigo_turno.like(f"{prefix}%"))
        codigos = self.db.execute(stmt).scalars().all()
        max_num = 0
        for codigo in codigos:
            suffix = codigo[len(prefix) :]
            if suffix.isdigit():
                max_num = max(max_num, int(suffix))
        return max_num + 1

    def create(self, turno: Turno) -> Turno:
        self.db.add(turno)
        self.db.commit()
        self.db.expire(turno)
        loaded = self.get_by_id(turno.id)
        return loaded if loaded is not None else turno

    def update(self, turno: Turno) -> Turno:
        self.db.add(turno)
        self.db.commit()
        self.db.expire(turno)
        loaded = self.get_by_id(turno.id)
        return loaded if loaded is not None else turno
