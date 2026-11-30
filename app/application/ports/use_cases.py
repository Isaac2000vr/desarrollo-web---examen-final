from typing import Protocol

from app.application.dtos.commands import (
    CreateReservationCommand,
    CreateUserCommand,
    LoginCommand,
    UpdateReservationCommand,
    UpdateUserCommand,
)
from app.application.dtos.queries import (
    GetReservationQuery,
    GetUserQuery,
    ListReservationsQuery,
    ListUsersQuery,
)
from app.application.dtos.responses import AuthDto, ReservationDto, UserDto
from app.domain.models import User


class AuthUseCasePort(Protocol):
    def login(self, command: LoginCommand) -> AuthDto: ...


class UserUseCasePort(Protocol):
    def create(self, command: CreateUserCommand, actor: User) -> UserDto: ...

    def get(self, query: GetUserQuery, actor: User) -> UserDto: ...

    def list(self, query: ListUsersQuery, actor: User) -> list[UserDto]: ...

    def update(self, user_id: str, command: UpdateUserCommand, actor: User) -> UserDto: ...

    def delete(self, user_id: str, actor: User) -> None: ...


class ReservationUseCasePort(Protocol):
    def create(self, command: CreateReservationCommand, actor: User) -> ReservationDto: ...

    def get(self, query: GetReservationQuery, actor: User) -> ReservationDto: ...

    def list(self, query: ListReservationsQuery, actor: User) -> list[ReservationDto]: ...

    def update(
        self,
        reservation_id: str,
        command: UpdateReservationCommand,
        actor: User,
    ) -> ReservationDto: ...

    def delete(self, reservation_id: str, actor: User) -> None: ...
