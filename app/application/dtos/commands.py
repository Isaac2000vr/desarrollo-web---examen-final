from dataclasses import dataclass
from datetime import date, time
from decimal import Decimal


@dataclass(frozen=True)
class LoginCommand:
    email: str
    password: str


@dataclass(frozen=True)
class CreateUserCommand:
    name: str
    email: str
    password: str
    role: str


@dataclass(frozen=True)
class UpdateUserCommand:
    name: str | None = None
    email: str | None = None
    password: str | None = None
    role: str | None = None
    is_active: bool | None = None


@dataclass(frozen=True)
class CreateReservationCommand:
    fecha: date
    hotel: str
    huesped: str
    fecha_inicio: date
    fecha_fin: date
    valor: Decimal
    habitacion: str
    num_acompanantes: int
    pais: str
    departamento: str
    ciudad: str
    hora_checkin: time
    hora_checkout: time
    empleado_atiende: str
    empleado_despide: str
    descripcion: str | None


@dataclass(frozen=True)
class UpdateReservationCommand:
    fecha: date
    hotel: str
    huesped: str
    fecha_inicio: date
    fecha_fin: date
    valor: Decimal
    habitacion: str
    num_acompanantes: int
    pais: str
    departamento: str
    ciudad: str
    hora_checkin: time
    hora_checkout: time
    empleado_atiende: str
    empleado_despide: str
    descripcion: str | None
