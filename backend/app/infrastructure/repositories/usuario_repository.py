"""Repositorio de acceso a datos para la entidad Usuario."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.enums import RolUsuario
from app.domain.models import Usuario


class UsuarioRepository:
    """Encapsula consultas y persistencia de usuarios."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, usuario_id: int) -> Usuario | None:
        return self.db.get(Usuario, usuario_id)

    def get_by_correo(self, correo: str) -> Usuario | None:
        stmt = select(Usuario).where(Usuario.correo == correo.strip().lower())
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_documento(self, documento_identidad: str) -> Usuario | None:
        stmt = select(Usuario).where(
            Usuario.documento_identidad == documento_identidad.strip()
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def list_all(
        self,
        rol: RolUsuario | None = None,
        activo: bool | None = None,
    ) -> list[Usuario]:
        stmt = select(Usuario).order_by(Usuario.id.asc())
        if rol is not None:
            stmt = stmt.where(Usuario.rol == rol)
        if activo is not None:
            stmt = stmt.where(Usuario.activo == activo)
        return list(self.db.execute(stmt).scalars().all())

    def create(self, usuario: Usuario) -> Usuario:
        self.db.add(usuario)
        self.db.commit()
        self.db.refresh(usuario)
        return usuario

    def update(self, usuario: Usuario) -> Usuario:
        self.db.add(usuario)
        self.db.commit()
        self.db.refresh(usuario)
        return usuario
