"""Router de autenticación y perfil de usuario actual."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.application.services.auth_service import AuthService
from app.domain.models import Usuario
from app.domain.schemas import (
    LoginRequest,
    TokenResponse,
    UsuarioRegistroRequest,
    UsuarioResponse,
)
from app.infrastructure.database import get_db
from app.presentation import get_current_user

router = APIRouter(prefix="/api/v1/auth", tags=["Autenticación"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo cliente",
)
def register(
    payload: UsuarioRegistroRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    return AuthService(db).register_user(payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Iniciar sesión y obtener JWT",
)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    return AuthService(db).authenticate(payload)


@router.get(
    "/me",
    response_model=UsuarioResponse,
    status_code=status.HTTP_200_OK,
    summary="Consultar perfil autenticado",
)
def get_me(current_user: Usuario = Depends(get_current_user)) -> UsuarioResponse:
    return UsuarioResponse.model_validate(current_user)
