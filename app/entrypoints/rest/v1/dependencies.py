from collections.abc import Iterator
from typing import Any

from litestar import Request
from litestar.di import Provide
from sqlalchemy.orm import Session

from app.adapters.output.persistence.reservation_repository import (
    SqlAlchemyReservationRepository,
)
from app.adapters.output.persistence.user_repository import SqlAlchemyUserRepository
from app.application.services.auth_service import AuthService
from app.application.services.reservation_service import ReservationService
from app.application.services.user_service import UserService
from app.common.config import Settings
from app.common.security import Argon2PasswordHasher, JwtTokenProvider
from app.domain.exceptions import AuthenticationError
from app.domain.models import User


def provide_settings(request: Request) -> Settings:
    return request.app.state.settings


def provide_password_hasher(request: Request) -> Argon2PasswordHasher:
    return request.app.state.password_hasher


def provide_token_provider(request: Request) -> JwtTokenProvider:
    return request.app.state.token_provider


def provide_db_session(request: Request) -> Iterator[Session]:
    session_factory = request.app.state.db.session_factory
    with session_factory() as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise


def provide_user_repository(db_session: Session) -> SqlAlchemyUserRepository:
    return SqlAlchemyUserRepository(db_session)


def provide_reservation_repository(db_session: Session) -> SqlAlchemyReservationRepository:
    return SqlAlchemyReservationRepository(db_session)


def provide_auth_service(
    user_repository: SqlAlchemyUserRepository,
    password_hasher: Argon2PasswordHasher,
    token_provider: JwtTokenProvider,
) -> AuthService:
    return AuthService(user_repository, password_hasher, token_provider)


def provide_user_service(
    user_repository: SqlAlchemyUserRepository,
    password_hasher: Argon2PasswordHasher,
) -> UserService:
    return UserService(user_repository, password_hasher)


def provide_reservation_service(
    reservation_repository: SqlAlchemyReservationRepository,
) -> ReservationService:
    return ReservationService(reservation_repository)


def provide_current_user(
    request: Request,
    user_repository: SqlAlchemyUserRepository,
    token_provider: JwtTokenProvider,
) -> User:
    header = request.headers.get("authorization", "")
    scheme, _, token = header.partition(" ")

    if scheme.lower() != "bearer" or not token.strip():
        raise AuthenticationError("Debe enviar el header Authorization: Bearer <token>.")

    payload: dict[str, Any] = token_provider.decode_token(token.strip())
    user_id = payload.get("sub")
    if not isinstance(user_id, str) or not user_id:
        raise AuthenticationError("El token no contiene un usuario vÃ¡lido.")

    user = user_repository.get_by_id(user_id)
    if user is None or not user.is_active:
        raise AuthenticationError("El usuario del token no existe o estÃ¡ inactivo.")

    return user


DEPENDENCIES = {
    "settings": Provide(provide_settings, sync_to_thread=False),
    "password_hasher": Provide(provide_password_hasher, sync_to_thread=False),
    "token_provider": Provide(provide_token_provider, sync_to_thread=False),
    # Los generadores no admiten sync_to_thread; se deja el valor por defecto.
    "db_session": Provide(provide_db_session),
    "user_repository": Provide(provide_user_repository, sync_to_thread=False),
    "reservation_repository": Provide(provide_reservation_repository, sync_to_thread=False),
    "auth_service": Provide(provide_auth_service, sync_to_thread=False),
    "user_service": Provide(provide_user_service, sync_to_thread=False),
    "reservation_service": Provide(provide_reservation_service, sync_to_thread=False),
    "current_user": Provide(provide_current_user, sync_to_thread=False),
}

