from dataclasses import dataclass
from datetime import date, datetime, time
from decimal import Decimal


@dataclass(frozen=True)
class UserDto:
    id: str
    name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime | None


@dataclass(frozen=True)
class ReservationDto:
    id: str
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
    created_by_id: str
    created_at: datetime | None
    updated_at: datetime | None


@dataclass(frozen=True)
class AuthDto:
    access_token: str
    token_type: str
    expires_in: int
    user: UserDto
