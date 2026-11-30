import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation

from app.domain.exceptions import DomainValidationError

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class Text:
    """Texto obligatorio, recortado y con longitud máxima."""

    value: str
    field: str
    max_length: int = 255

    def __post_init__(self) -> None:
        if not isinstance(self.value, str):
            raise DomainValidationError(f"El campo {self.field} debe ser texto.", self.field)
        cleaned = self.value.strip()
        if not cleaned:
            raise DomainValidationError(f"El campo {self.field} es obligatorio.", self.field)
        if len(cleaned) > self.max_length:
            raise DomainValidationError(
                f"El campo {self.field} no puede superar {self.max_length} caracteres.",
                self.field,
            )
        object.__setattr__(self, "value", cleaned)


@dataclass(frozen=True)
class Email:
    value: str

    def __post_init__(self) -> None:
        cleaned = Text(self.value, "email", 255).value.lower()
        if not _EMAIL_PATTERN.match(cleaned):
            raise DomainValidationError("El correo electrónico no es válido.", "email")
        object.__setattr__(self, "value", cleaned)


@dataclass(frozen=True)
class Password:
    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str) or len(self.value) < 8:
            raise DomainValidationError(
                "La contraseña debe tener al menos 8 caracteres.",
                "password",
            )
        if len(self.value) > 128:
            raise DomainValidationError(
                "La contraseña no puede superar 128 caracteres.",
                "password",
            )


@dataclass(frozen=True)
class DateRange:
    start: date
    end: date

    def __post_init__(self) -> None:
        if self.end < self.start:
            raise DomainValidationError(
                "La fecha de fin no puede ser anterior a la fecha de inicio.",
                "fecha_fin",
            )


@dataclass(frozen=True)
class Money:
    amount: Decimal

    def __post_init__(self) -> None:
        try:
            amount = Decimal(str(self.amount))
        except (InvalidOperation, ValueError) as exc:
            raise DomainValidationError("El valor debe ser un número válido.", "valor") from exc
        if amount < 0:
            raise DomainValidationError("El valor no puede ser negativo.", "valor")
        object.__setattr__(self, "amount", amount.quantize(Decimal("0.01")))


@dataclass(frozen=True)
class GuestCount:
    value: int

    def __post_init__(self) -> None:
        if self.value < 0:
            raise DomainValidationError(
                "El número de acompañantes no puede ser negativo.",
                "num_acompanantes",
            )
