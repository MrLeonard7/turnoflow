"""Enumeraciones oficiales del dominio TurnoFlow."""

from enum import Enum


class RolUsuario(str, Enum):
    """Roles de acceso en el sistema."""

    CLIENTE = "cliente"
    OPERARIO = "operario"
    ADMIN = "admin"


class EstadoTurno(str, Enum):
    """Ciclo de vida de un turno o cita."""

    PENDIENTE = "pendiente"
    EN_ATENCION = "en_atencion"
    ATENDIDO = "atendido"
    CANCELADO = "cancelado"
    NO_PRESENTADO = "no_presentado"


class PrioridadTurno(str, Enum):
    """Prioridad de atención en cola."""

    NORMAL = "normal"
    PREFERENCIAL = "preferencial"
    URGENTE = "urgente"
