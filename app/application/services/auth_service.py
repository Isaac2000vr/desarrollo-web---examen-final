from app.application.dtos.commands import LoginCommand
from app.application.dtos.responses import AuthDto
from app.application.mappers import auth_to_dto
from app.application.ports.security import PasswordHasherPort, TokenProviderPort
from app.domain.exceptions import AuthenticationError
from app.domain.ports.user_repository import UserRepositoryPort
from app.domain.value_objects import Email


class AuthService:
    def __init__(
        self,
        users: UserRepositoryPort,
        password_hasher: PasswordHasherPort,
        token_provider: TokenProviderPort,
    ) -> None:
        self._users = users
        self._password_hasher = password_hasher
        self._token_provider = token_provider

    def login(self, command: LoginCommand) -> AuthDto:
        email = Email(command.email).value
        user = self._users.get_by_email(email)

        if user is None or not self._password_hasher.verify(command.password, user.password_hash):
            raise AuthenticationError("Correo o contraseña incorrectos.")

        if not user.is_active:
            raise AuthenticationError("El usuario está inactivo. Contacte a un administrador.")

        token, expires_in = self._token_provider.create_access_token(user)
        return auth_to_dto(token, "bearer", expires_in, user)
