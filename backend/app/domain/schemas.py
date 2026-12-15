"""Esquemas Pydantic v2 para validación de entrada y serialización de respuestas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.domain.enums import EstadoTurno, PrioridadTurno, RolUsuario


class HealthResponse(BaseModel):
    """Estado general de la API y conectividad con base de datos."""

    status: str
    service: str
    version: str
    environment: str
    database: str


class LoginRequest(BaseModel):
    """Credenciales de inicio de sesión."""

    correo: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UsuarioRegistroRequest(BaseModel):
    """Datos públicos de registro para nuevos clientes."""

    nombre_completo: str = Field(..., min_length=3, max_length=120)
    documento_identidad: str | None = Field(default=None, min_length=4, max_length=30)
    correo: EmailStr
    telefono: str | None = Field(default=None, max_length=30)
    password: str = Field(..., min_length=8, max_length=128)


class UsuarioAdminCreateRequest(UsuarioRegistroRequest):
    """Creación de usuario por un administrador con rol configurable."""

    rol: RolUsuario = RolUsuario.CLIENTE
    activo: bool = True


class UsuarioUpdateRequest(BaseModel):
    """Actualización parcial de datos de usuario (solo administrador)."""

    nombre_completo: str | None = Field(default=None, min_length=3, max_length=120)
    documento_identidad: str | None = Field(default=None, min_length=4, max_length=30)
    telefono: str | None = Field(default=None, max_length=30)
    rol: RolUsuario | None = None
    activo: bool | None = None


class UsuarioResponse(BaseModel):
    """Representación pública de usuario sin hash de contraseña."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre_completo: str
    documento_identidad: str | None
    correo: EmailStr
    telefono: str | None
    rol: RolUsuario
    activo: bool
    creado_en: datetime
    actualizado_en: datetime


class TokenResponse(BaseModel):
    """Respuesta de autenticación con token JWT Bearer."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
    usuario: UsuarioResponse


class ServicioCreateRequest(BaseModel):
    """Creación de un servicio del centro de atención."""

    codigo: str = Field(..., min_length=2, max_length=10, pattern=r"^[A-Za-z0-9_-]+$")
    nombre: str = Field(..., min_length=3, max_length=100)
    descripcion: str | None = Field(default=None, max_length=500)
    duracion_estimada_min: int = Field(default=15, ge=1, le=240)
    modulo_atencion: str | None = Field(default=None, max_length=50)
    activo: bool = True


class ServicioUpdateRequest(BaseModel):
    """Actualización parcial de un servicio."""

    nombre: str | None = Field(default=None, min_length=3, max_length=100)
    descripcion: str | None = Field(default=None, max_length=500)
    duracion_estimada_min: int | None = Field(default=None, ge=1, le=240)
    modulo_atencion: str | None = Field(default=None, max_length=50)
    activo: bool | None = None


class ServicioResponse(BaseModel):
    """Representación de un servicio disponible."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo: str
    nombre: str
    descripcion: str | None
    duracion_estimada_min: int
    modulo_atencion: str | None
    activo: bool
    creado_en: datetime
    actualizado_en: datetime


class TurnoCreateRequest(BaseModel):
    """Solicitud de creación de turno."""

    servicio_id: int = Field(..., ge=1)
    operario_id: int | None = Field(default=None, ge=1)
    prioridad: PrioridadTurno = PrioridadTurno.NORMAL
    fecha_programada: datetime | None = None
    observaciones: str | None = Field(default=None, max_length=500)
    usuario_id: int | None = Field(
        default=None,
        ge=1,
        description="Opcional para operarios o administradores que registran turnos de terceros.",
    )


class TurnoEstadoUpdateRequest(BaseModel):
    """Cambio de estado en el ciclo de vida de un turno."""

    estado: EstadoTurno
    observaciones: str | None = Field(default=None, max_length=500)


class TurnoLlamarSiguienteRequest(BaseModel):
    """Parámetros opcionales para llamar el siguiente turno de la cola."""

    servicio_id: int | None = Field(default=None, ge=1)
    observaciones: str | None = Field(default=None, max_length=500)


class TurnoResponse(BaseModel):
    """Detalle completo de un turno para usuarios autorizados."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo_turno: str
    usuario_id: int
    servicio_id: int
    operario_id: int | None
    estado: EstadoTurno
    prioridad: PrioridadTurno
    fecha_programada: datetime
    llamado_en: datetime | None
    finalizado_en: datetime | None
    observaciones: str | None
    creado_en: datetime
    actualizado_en: datetime
    servicio_codigo: str | None = None
    servicio_nombre: str | None = None
    modulo_atencion: str | None = None
    cliente_nombre: str | None = None
    operario_nombre: str | None = None


class TurnoColaItemResponse(BaseModel):
    """Vista pública para pantallas de sala sin información personal identificable."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo_turno: str
    servicio_codigo: str | None = None
    servicio_nombre: str | None = None
    modulo_atencion: str | None = None
    estado: EstadoTurno
    prioridad: PrioridadTurno
    llamado_en: datetime | None
    fecha_programada: datetime
