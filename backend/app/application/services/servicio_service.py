"""Casos de uso para la gestión del catálogo de servicios."""

from sqlalchemy.orm import Session

from app.application import ConflictError, NotFoundError
from app.domain.models import Servicio
from app.domain.schemas import ServicioCreateRequest, ServicioUpdateRequest
from app.infrastructure.repositories.servicio_repository import ServicioRepository


class ServicioService:
    """Administra reglas de negocio del catálogo de servicios."""

    def __init__(self, db: Session) -> None:
        self.repo = ServicioRepository(db)

    def list_servicios(self, solo_activos: bool = False) -> list[Servicio]:
        return self.repo.list_all(solo_activos=solo_activos)

    def get_servicio(self, servicio_id: int) -> Servicio:
        servicio = self.repo.get_by_id(servicio_id)
        if not servicio:
            raise NotFoundError(f"Servicio con id {servicio_id} no encontrado.")
        return servicio

    def create_servicio(self, data: ServicioCreateRequest) -> Servicio:
        codigo_norm = data.codigo.strip().upper()
        nombre_norm = data.nombre.strip()

        if self.repo.get_by_codigo(codigo_norm):
            raise ConflictError(f"Ya existe un servicio con el código '{codigo_norm}'.")
        if self.repo.get_by_nombre(nombre_norm):
            raise ConflictError(f"Ya existe un servicio con el nombre '{nombre_norm}'.")

        servicio = Servicio(
            codigo=codigo_norm,
            nombre=nombre_norm,
            descripcion=data.descripcion.strip() if data.descripcion else None,
            duracion_estimada_min=data.duracion_estimada_min,
            modulo_atencion=data.modulo_atencion.strip() if data.modulo_atencion else None,
            activo=data.activo,
        )
        return self.repo.create(servicio)

    def update_servicio(self, servicio_id: int, data: ServicioUpdateRequest) -> Servicio:
        servicio = self.get_servicio(servicio_id)

        if data.nombre is not None:
            nombre_norm = data.nombre.strip()
            existing = self.repo.get_by_nombre(nombre_norm)
            if existing and existing.id != servicio.id:
                raise ConflictError(f"Ya existe un servicio con el nombre '{nombre_norm}'.")
            servicio.nombre = nombre_norm

        if data.descripcion is not None:
            servicio.descripcion = data.descripcion.strip()
        if data.duracion_estimada_min is not None:
            servicio.duracion_estimada_min = data.duracion_estimada_min
        if data.modulo_atencion is not None:
            servicio.modulo_atencion = data.modulo_atencion.strip()
        if data.activo is not None:
            servicio.activo = data.activo

        return self.repo.update(servicio)

    def deactivate_servicio(self, servicio_id: int) -> Servicio:
        servicio = self.get_servicio(servicio_id)
        servicio.activo = False
        return self.repo.update(servicio)
