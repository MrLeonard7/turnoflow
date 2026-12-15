"""Router de gestión de usuarios con control de acceso por rol."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.application import ForbiddenError
from app.application.services.auth_service import AuthService
from app.domain.enums import RolUsuario
from app.domain.models import Usuario
from app.domain.schemas import (
    UsuarioAdminCreateRequest,
    UsuarioResponse,
    UsuarioUpdateRequest,
)
from app.infrastructure.database import get_db
from app.presentation import get_current_user, require_roles

router = APIRouter(prefix="/api/v1/usuarios", tags=["Usuarios"])


@router.get(
    "",
    response_model=list[UsuarioResponse],
    summary="Listar usuarios (admin u operario)",
)
def list_usuarios(
    rol: RolUsuario | None = Query(default=None),
    activo: bool | None = Query(default=None),
    _current_user: Usuario = Depends(
        require_roles(RolUsuario.ADMIN, RolUsuario.OPERARIO)
    ),
    db: Session = Depends(get_db),
) -> list[UsuarioResponse]:
    usuarios = AuthService(db).list_users(rol=rol, activo=activo)
    return [UsuarioResponse.model_validate(u) for u in usuarios]


@router.get(
    "/operarios",
    response_model=list[UsuarioResponse],
    summary="Listar operarios activos disponibles",
)
def list_operarios(
    _current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[UsuarioResponse]:
    operarios = AuthService(db).list_users(rol=RolUsuario.OPERARIO, activo=True)
    return [UsuarioResponse.model_validate(u) for u in operarios]


@router.post(
    "",
    response_model=UsuarioResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear usuario con rol específico (solo admin)",
)
def create_usuario(
    payload: UsuarioAdminCreateRequest,
    _current_user: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> UsuarioResponse:
    usuario = AuthService(db).create_user_by_admin(payload)
    return UsuarioResponse.model_validate(usuario)


@router.get(
    "/{usuario_id}",
    response_model=UsuarioResponse,
    summary="Consultar detalle de usuario",
)
def get_usuario(
    usuario_id: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UsuarioResponse:
    if (
        current_user.rol == RolUsuario.CLIENTE
        and current_user.id != usuario_id
    ):
        raise ForbiddenError("No tiene permisos para consultar otro usuario.")
    usuario = AuthService(db).get_user_by_id(usuario_id)
    return UsuarioResponse.model_validate(usuario)


@router.patch(
    "/{usuario_id}",
    response_model=UsuarioResponse,
    summary="Actualizar usuario (solo admin)",
)
def update_usuario(
    usuario_id: int,
    payload: UsuarioUpdateRequest,
    _current_user: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> UsuarioResponse:
    usuario = AuthService(db).update_user(usuario_id, payload)
    return UsuarioResponse.model_validate(usuario)
