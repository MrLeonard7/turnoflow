"""Casos de uso de autenticación y gestión de usuarios."""

from sqlalchemy.orm import Session

from app.application import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
)
from app.core.config import settings
from app.core.security import create_access_token, hash_password, verify_password
from app.domain.enums import RolUsuario
from app.domain.models import Usuario
from app.domain.schemas import (
    LoginRequest,
    TokenResponse,
    UsuarioAdminCreateRequest,
    UsuarioRegistroRequest,
    UsuarioResponse,
    UsuarioUpdateRequest,
)
from app.infrastructure.repositories.usuario_repository import UsuarioRepository


class AuthService:
    """Gestiona registro, inicio de sesión y administración de cuentas."""

    def __init__(self, db: Session) -> None:
        self.repo = UsuarioRepository(db)

    def _ensure_unique_identity(
        self,
        correo: str | None = None,
        documento_identidad: str | None = None,
        exclude_user_id: int | None = None,
    ) -> None:
        if correo:
            existing_email = self.repo.get_by_correo(correo)
            if existing_email and existing_email.id != exclude_user_id:
                raise ConflictError("Ya existe un usuario registrado con ese correo.")

        if documento_identidad:
            existing_doc = self.repo.get_by_documento(documento_identidad)
            if existing_doc and existing_doc.id != exclude_user_id:
                raise ConflictError(
                    "Ya existe un usuario registrado con ese documento de identidad."
                )

    def _build_token_response(self, usuario: Usuario) -> TokenResponse:
        token = create_access_token(subject=str(usuario.id), role=usuario.rol.value)
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            usuario=UsuarioResponse.model_validate(usuario),
        )

    def register_user(self, data: UsuarioRegistroRequest) -> TokenResponse:
        correo_norm = data.correo.strip().lower()
        doc_norm = data.documento_identidad.strip() if data.documento_identidad else None
        self._ensure_unique_identity(correo=correo_norm, documento_identidad=doc_norm)

        usuario = Usuario(
            nombre_completo=data.nombre_completo.strip(),
            documento_identidad=doc_norm,
            correo=correo_norm,
            telefono=data.telefono.strip() if data.telefono else None,
            password_hash=hash_password(data.password),
            rol=RolUsuario.CLIENTE,
            activo=True,
        )
        created = self.repo.create(usuario)
        return self._build_token_response(created)

    def authenticate(self, data: LoginRequest) -> TokenResponse:
        usuario = self.repo.get_by_correo(data.correo)
        if not usuario or not verify_password(data.password, usuario.password_hash):
            raise UnauthorizedError("Correo o contraseña incorrectos.")

        if not usuario.activo:
            raise ForbiddenError("La cuenta de usuario se encuentra inactiva.")

        return self._build_token_response(usuario)

    def create_user_by_admin(self, data: UsuarioAdminCreateRequest) -> Usuario:
        correo_norm = data.correo.strip().lower()
        doc_norm = data.documento_identidad.strip() if data.documento_identidad else None
        self._ensure_unique_identity(correo=correo_norm, documento_identidad=doc_norm)

        usuario = Usuario(
            nombre_completo=data.nombre_completo.strip(),
            documento_identidad=doc_norm,
            correo=correo_norm,
            telefono=data.telefono.strip() if data.telefono else None,
            password_hash=hash_password(data.password),
            rol=data.rol,
            activo=data.activo,
        )
        return self.repo.create(usuario)

    def get_user_by_id(self, usuario_id: int) -> Usuario:
        usuario = self.repo.get_by_id(usuario_id)
        if not usuario:
            raise NotFoundError(f"Usuario con id {usuario_id} no encontrado.")
        return usuario

    def list_users(
        self,
        rol: RolUsuario | None = None,
        activo: bool | None = None,
    ) -> list[Usuario]:
        return self.repo.list_all(rol=rol, activo=activo)

    def update_user(self, usuario_id: int, data: UsuarioUpdateRequest) -> Usuario:
        usuario = self.get_user_by_id(usuario_id)

        if data.documento_identidad is not None:
            doc_norm = data.documento_identidad.strip()
            self._ensure_unique_identity(
                documento_identidad=doc_norm,
                exclude_user_id=usuario.id,
            )
            usuario.documento_identidad = doc_norm

        if data.nombre_completo is not None:
            usuario.nombre_completo = data.nombre_completo.strip()
        if data.telefono is not None:
            usuario.telefono = data.telefono.strip()
        if data.rol is not None:
            usuario.rol = data.rol
        if data.activo is not None:
            usuario.activo = data.activo

        return self.repo.update(usuario)
