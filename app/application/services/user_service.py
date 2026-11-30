from app.application.dtos.commands import CreateUserCommand, UpdateUserCommand
from app.application.dtos.queries import GetUserQuery, ListUsersQuery
from app.application.dtos.responses import UserDto
from app.application.mappers import user_to_dto
from app.application.ports.security import PasswordHasherPort
from app.domain.constants import Role
from app.domain.exceptions import AuthorizationError, ConflictError, NotFoundError
from app.domain.models import User
from app.domain.policies import require_admin, require_self_or_admin
from app.domain.ports.user_repository import UserRepositoryPort
from app.domain.value_objects import Email, Password


class UserService:
    def __init__(self, users: UserRepositoryPort, password_hasher: PasswordHasherPort) -> None:
        self._users = users
        self._password_hasher = password_hasher

    def create(self, command: CreateUserCommand, actor: User) -> UserDto:
        require_admin(actor)

        email = Email(command.email).value
        password = Password(command.password).value
        role = Role.parse(command.role)

        if self._users.get_by_email(email) is not None:
            raise ConflictError("Ya existe un usuario con ese correo electrónico.")

        user = User.create(
            name=command.name,
            email=email,
            password_hash=self._password_hasher.hash(password),
            role=role,
        )
        return user_to_dto(self._users.create(user))

    def get(self, query: GetUserQuery, actor: User) -> UserDto:
        user = self._users.get_by_id(query.user_id)
        if user is None:
            raise NotFoundError("Usuario no encontrado.")
        require_self_or_admin(actor, user.id)
        return user_to_dto(user)

    def list(self, query: ListUsersQuery, actor: User) -> list[UserDto]:
        require_admin(actor)
        return [user_to_dto(user) for user in self._users.list_all()]

    def update(self, user_id: str, command: UpdateUserCommand, actor: User) -> UserDto:
        user = self._users.get_by_id(user_id)
        if user is None:
            raise NotFoundError("Usuario no encontrado.")

        require_self_or_admin(actor, user.id)

        if command.name is not None:
            user.rename(command.name)

        if command.email is not None:
            email = Email(command.email).value
            other = self._users.get_by_email(email)
            if other is not None and other.id != user.id:
                raise ConflictError("Ya existe un usuario con ese correo electrónico.")
            user.change_email(email)

        if command.password is not None:
            password = Password(command.password).value
            user.password_hash = self._password_hasher.hash(password)

        if command.role is not None:
            if not actor.is_admin:
                raise AuthorizationError("Solo un administrador puede cambiar roles.")
            new_role = Role.parse(command.role)
            if user.is_admin and new_role is not Role.ADMIN and self._users.count_admins() <= 1:
                raise ConflictError("No se puede quitar el rol al último administrador.")
            user.change_role(new_role)

        if command.is_active is not None:
            if not actor.is_admin:
                raise AuthorizationError("Solo un administrador puede activar o desactivar usuarios.")
            if user.is_admin and not command.is_active and self._users.count_admins() <= 1:
                raise ConflictError("No se puede desactivar al último administrador.")
            user.is_active = command.is_active

        return user_to_dto(self._users.update(user))

    def delete(self, user_id: str, actor: User) -> None:
        require_admin(actor)

        user = self._users.get_by_id(user_id)
        if user is None:
            raise NotFoundError("Usuario no encontrado.")

        if user.id == actor.id:
            raise ConflictError("No puede eliminar su propio usuario.")

        if user.is_admin and self._users.count_admins() <= 1:
            raise ConflictError("No se puede eliminar al último administrador.")

        self._users.delete(user.id)
