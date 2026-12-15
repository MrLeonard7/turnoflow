"""Capa de aplicación: reglas de negocio, casos de uso y excepciones de dominio."""


class AppError(Exception):
    """Excepción base de la capa de aplicación desacoplada del transporte HTTP."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class BusinessRuleError(AppError):
    """Error por incumplimiento de una regla de negocio (HTTP 400)."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=400)


class UnauthorizedError(AppError):
    """Error de autenticación inválida o ausente (HTTP 401)."""

    def __init__(self, message: str = "No autorizado.") -> None:
        super().__init__(message, status_code=401)


class ForbiddenError(AppError):
    """Error de permisos insuficientes para la operación (HTTP 403)."""

    def __init__(self, message: str = "No tiene permisos para realizar esta acción.") -> None:
        super().__init__(message, status_code=403)


class NotFoundError(AppError):
    """Recurso solicitado no encontrado (HTTP 404)."""

    def __init__(self, message: str = "Recurso no encontrado.") -> None:
        super().__init__(message, status_code=404)


class ConflictError(AppError):
    """Conflicto de unicidad o estado duplicado (HTTP 409)."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=409)
