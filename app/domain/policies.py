from app.domain.exceptions import AuthorizationError


def require_admin(actor) -> None:
    if not actor.is_admin:
        raise AuthorizationError("Solo un administrador puede realizar esta operación.")


def require_self_or_admin(actor, user_id: str) -> None:
    if not actor.is_admin and actor.id != user_id:
        raise AuthorizationError("No tiene permisos para acceder a este usuario.")


def require_owner_or_admin(actor, owner_id: str) -> None:
    if not actor.is_admin and actor.id != owner_id:
        raise AuthorizationError("No tiene permisos para acceder a este recurso.")
