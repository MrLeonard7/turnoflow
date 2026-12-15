"""Repositorio de acceso a datos para la entidad Servicio."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models import Servicio


class ServicioRepository:
    """Encapsula consultas y persistencia del catálogo de servicios."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, servicio_id: int) -> Servicio | None:
        return self.db.get(Servicio, servicio_id)

    def get_by_codigo(self, codigo: str) -> Servicio | None:
        stmt = select(Servicio).where(Servicio.codigo == codigo.strip().upper())
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_nombre(self, nombre: str) -> Servicio | None:
        stmt = select(Servicio).where(Servicio.nombre == nombre.strip())
        return self.db.execute(stmt).scalar_one_or_none()

    def list_all(self, solo_activos: bool = False) -> list[Servicio]:
        stmt = select(Servicio).order_by(Servicio.id.asc())
        if solo_activos:
            stmt = stmt.where(Servicio.activo.is_(True))
        return list(self.db.execute(stmt).scalars().all())

    def create(self, servicio: Servicio) -> Servicio:
        self.db.add(servicio)
        self.db.commit()
        self.db.refresh(servicio)
        return servicio

    def update(self, servicio: Servicio) -> Servicio:
        self.db.add(servicio)
        self.db.commit()
        self.db.refresh(servicio)
        return servicio
