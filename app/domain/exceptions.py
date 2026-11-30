class DomainError(Exception):
    """Error base del dominio."""


class DomainValidationError(DomainError):
    """Una regla del caso de uso no se cumple."""

    def __init__(self, message: str, field: str | None = None) -> None:
        super().__init__(message)
        self.field = field


class NotFoundError(DomainError):
    """El recurso solicitado no existe."""


class ConflictError(DomainError):
    """El estado actual impide completar la operación."""


class AuthenticationError(DomainError):
    """Las credenciales o el token no son válidos."""


class AuthorizationError(DomainError):
    """El usuario autenticado no tiene permisos para la operación."""
