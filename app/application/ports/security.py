from typing import Any, Protocol

from app.domain.models import User


class PasswordHasherPort(Protocol):
    def hash(self, plain_password: str) -> str: ...

    def verify(self, plain_password: str, password_hash: str) -> bool: ...


class TokenProviderPort(Protocol):
    def create_access_token(self, user: User) -> tuple[str, int]: ...

    def decode_token(self, token: str) -> dict[str, Any]: ...
