from litestar import Request, Response

from app.domain.exceptions import (
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    DomainValidationError,
    NotFoundError,
)


def _body(exc: Exception) -> dict[str, str]:
    return {"detail": str(exc)}


def domain_validation_handler(request: Request, exc: DomainValidationError) -> Response:
    body = _body(exc)
    if exc.field:
        body["field"] = exc.field
    return Response(body, status_code=400)


def authentication_handler(request: Request, exc: AuthenticationError) -> Response:
    return Response(
        _body(exc),
        status_code=401,
        headers={"WWW-Authenticate": "Bearer"},
    )


def authorization_handler(request: Request, exc: AuthorizationError) -> Response:
    return Response(_body(exc), status_code=403)


def not_found_handler(request: Request, exc: NotFoundError) -> Response:
    return Response(_body(exc), status_code=404)


def conflict_handler(request: Request, exc: ConflictError) -> Response:
    return Response(_body(exc), status_code=409)


EXCEPTION_HANDLERS = {
    DomainValidationError: domain_validation_handler,
    AuthenticationError: authentication_handler,
    AuthorizationError: authorization_handler,
    NotFoundError: not_found_handler,
    ConflictError: conflict_handler,
}
