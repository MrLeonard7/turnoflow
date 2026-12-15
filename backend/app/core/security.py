"""Utilidades criptográficas sin dependencias compiladas (PBKDF2-HMAC + PyJWT)."""

from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
from typing import Any

import jwt

from app.core.config import settings

PBKDF2_PREFIX = "pbkdf2_sha256"
PBKDF2_ALGORITHM = "sha256"
PBKDF2_ITERATIONS = 260_000
SALT_BYTES = 16


def hash_password(
    password: str,
    salt_hex: str | None = None,
    iterations: int = PBKDF2_ITERATIONS,
) -> str:
    """Genera un hash PBKDF2-HMAC-SHA256 con salt aleatorio en formato portable."""
    if not password:
        raise ValueError("La contraseña no puede estar vacía.")

    salt_value = salt_hex if salt_hex is not None else secrets.token_hex(SALT_BYTES)
    salt_bytes = bytes.fromhex(salt_value)
    derived = hashlib.pbkdf2_hmac(
        PBKDF2_ALGORITHM,
        password.encode("utf-8"),
        salt_bytes,
        iterations,
    )
    return f"{PBKDF2_PREFIX}${iterations}${salt_value}${derived.hex()}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica una contraseña en texto plano comparando en tiempo constante."""
    if not plain_password or not hashed_password:
        return False

    parts = hashed_password.split("$")
    if len(parts) != 4:
        return False

    prefix, iterations_str, salt_hex, expected_hash = parts
    if prefix != PBKDF2_PREFIX:
        return False

    try:
        iterations = int(iterations_str)
        if iterations <= 0:
            return False
        salt_bytes = bytes.fromhex(salt_hex)
    except ValueError:
        return False

    derived = hashlib.pbkdf2_hmac(
        PBKDF2_ALGORITHM,
        plain_password.encode("utf-8"),
        salt_bytes,
        iterations,
    ).hex()
    return hmac.compare_digest(derived, expected_hash)


def create_access_token(
    subject: str,
    role: str,
    expires_minutes: int | None = None,
) -> str:
    """Emite un token JWT Bearer firmado con HS256."""
    minutes = (
        expires_minutes
        if expires_minutes is not None
        else settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": str(subject),
        "rol": role,
        "iat": now,
        "exp": now + timedelta(minutes=minutes),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    """Decodifica y valida un token JWT Bearer."""
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError as exc:
        raise ValueError("El token de acceso ha expirado.") from exc
    except jwt.InvalidTokenError as exc:
        raise ValueError("Token de acceso inválido.") from exc

    if not payload.get("sub"):
        raise ValueError("El token no contiene identificador de sujeto.")
    return payload
