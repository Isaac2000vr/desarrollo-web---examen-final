from enum import Enum

from app.domain.exceptions import DomainValidationError


class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"

    @classmethod
    def parse(cls, value: "Role | str") -> "Role":
        if isinstance(value, cls):
            return value
        try:
            return cls(str(value).strip().lower())
        except ValueError as exc:
            raise DomainValidationError("Rol inválido. Use 'admin' o 'user'.", "role") from exc
