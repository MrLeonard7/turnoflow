"""Capa de presentación: dependencias HTTP, seguridad Bearer y routers FastAPI."""

from collections.abc import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.application import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.domain.enums import RolUsuario
from app.domain.models import Usuario
from app.infrastructure.database import get_db
from app.infrastructure.repositories.usuario_repository import UsuarioRepository

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    """Obtiene y valida el usuario autenticado desde el token JWT Bearer."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Se requiere un token de autenticación Bearer.")

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (ValueError, KeyError, TypeError) as exc:
        raise UnauthorizedError("Token de acceso inválido o expirado.") from exc

    usuario = UsuarioRepository(db).get_by_id(user_id)
    if not usuario:
        raise UnauthorizedError("El usuario asociado al token no existe.")
    if not usuario.activo:
        raise ForbiddenError("La cuenta de usuario se encuentra inactiva.")

    return usuario


def require_roles(*allowed_roles: RolUsuario) -> Callable[[Usuario], Usuario]:
    """Genera una dependencia que exige uno de los roles permitidos."""

    def _role_checker(current_user: Usuario = Depends(get_current_user)) -> Usuario:
        if current_user.rol not in allowed_roles:
            raise ForbiddenError("No tiene el rol requerido para acceder a este recurso.")
        return current_user

    return _role_checker
