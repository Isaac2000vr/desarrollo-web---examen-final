from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from pwdlib import PasswordHash

from app.domain.constants import Role
from app.domain.exceptions import AuthenticationError


class Argon2PasswordHasher:
    """Adaptador de salida para el hashing de contraseñas con Argon2."""

    def __init__(self) -> None:
        self._hasher = PasswordHash.recommended()

    def hash(self, plain_password: str) -> str:
        return self._hasher.hash(plain_password)

    def verify(self, plain_password: str, password_hash: str) -> bool:
        try:
            return self._hasher.verify(plain_password, password_hash)
        except Exception:
            return False


class JwtTokenProvider:
    """Adaptador de salida para crear y validar JSON Web Tokens."""

    def __init__(self, secret: str, algorithm: str = "HS256", expire_minutes: int = 120) -> None:
        self._secret = secret
        self._algorithm = algorithm
        self._expire_minutes = expire_minutes

    @property
    def expire_seconds(self) -> int:
        return self._expire_minutes * 60

    def create_access_token(self, user: Any) -> tuple[str, int]:
        now = datetime.now(timezone.utc)
        expire = now + timedelta(minutes=self._expire_minutes)
        role = user.role.value if isinstance(user.role, Role) else str(user.role)
        payload = {
            "sub": user.id,
            "email": user.email,
            "role": role,
            "iat": now,
            "exp": expire,
        }
        token = jwt.encode(payload, self._secret, algorithm=self._algorithm)
        return token, self.expire_seconds

    def decode_token(self, token: str) -> dict[str, Any]:
        try:
            return jwt.decode(token, self._secret, algorithms=[self._algorithm])
        except jwt.PyJWTError as exc:
            raise AuthenticationError("Token inválido o expirado") from exc
