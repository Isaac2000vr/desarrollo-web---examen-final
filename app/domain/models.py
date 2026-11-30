from dataclasses import dataclass
from datetime import date, datetime, time, timezone
from decimal import Decimal
from uuid import uuid4

from app.domain.constants import Role
from app.domain.exceptions import DomainValidationError
from app.domain.value_objects import (
    DateRange,
    Email,
    GuestCount,
    Money,
    Text,
)


@dataclass
class User:
    id: str
    name: str
    email: str
    password_hash: str
    role: Role
    is_active: bool = True
    created_at: datetime | None = None

    @classmethod
    def create(
        cls,
        *,
        name: str,
        email: str,
        password_hash: str,
        role: Role | str,
    ) -> "User":
        return cls(
            id=str(uuid4()),
            name=Text(name, "name", 120).value,
            email=Email(email).value,
            password_hash=password_hash,
            role=Role.parse(role),
            is_active=True,
            created_at=datetime.now(timezone.utc),
        )

    def rename(self, name: str) -> None:
        self.name = Text(name, "name", 120).value

    def change_email(self, email: str) -> None:
        self.email = Email(email).value

    def change_role(self, role: Role | str) -> None:
        self.role = Role.parse(role)

    @property
    def is_admin(self) -> bool:
        return self.role is Role.ADMIN


def validate_reservation_fields(
    *,
    fecha: date,
    hotel: str,
    huesped: str,
    fecha_inicio: date,
    fecha_fin: date,
    valor: Decimal,
    habitacion: str,
    num_acompanantes: int,
    pais: str,
    departamento: str,
    ciudad: str,
    hora_checkin: time,
    hora_checkout: time,
    empleado_atiende: str,
    empleado_despide: str,
    descripcion: str | None,
) -> dict:
    DateRange(fecha_inicio, fecha_fin)
    Money(valor)
    GuestCount(num_acompanantes)

    clean_description = descripcion.strip() if isinstance(descripcion, str) else None
    if clean_description and len(clean_description) > 500:
        raise DomainValidationError(
            "La descripción no puede superar 500 caracteres.",
            "descripcion",
        )

    if fecha > fecha_inicio:
        raise DomainValidationError(
            "La fecha de la reserva no puede ser posterior al inicio de la estadía.",
            "fecha",
        )

    return {
        "fecha": fecha,
        "hotel": Text(hotel, "hotel", 120).value,
        "huesped": Text(huesped, "huesped", 120).value,
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "valor": Money(valor).amount,
        "habitacion": Text(habitacion, "habitacion", 30).value,
        "num_acompanantes": GuestCount(num_acompanantes).value,
        "pais": Text(pais, "pais", 80).value,
        "departamento": Text(departamento, "departamento", 80).value,
        "ciudad": Text(ciudad, "ciudad", 80).value,
        "hora_checkin": hora_checkin,
        "hora_checkout": hora_checkout,
        "empleado_atiende": Text(empleado_atiende, "empleado_atiende", 120).value,
        "empleado_despide": Text(empleado_despide, "empleado_despide", 120).value,
        "descripcion": clean_description or None,
    }


@dataclass
class Reservation:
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
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def create(
        cls,
        *,
        fecha: date,
        hotel: str,
        huesped: str,
        fecha_inicio: date,
        fecha_fin: date,
        valor: Decimal,
        habitacion: str,
        num_acompanantes: int,
        pais: str,
        departamento: str,
        ciudad: str,
        hora_checkin: time,
        hora_checkout: time,
        empleado_atiende: str,
        empleado_despide: str,
        descripcion: str | None,
        created_by_id: str,
    ) -> "Reservation":
        values = validate_reservation_fields(
            fecha=fecha,
            hotel=hotel,
            huesped=huesped,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            valor=valor,
            habitacion=habitacion,
            num_acompanantes=num_acompanantes,
            pais=pais,
            departamento=departamento,
            ciudad=ciudad,
            hora_checkin=hora_checkin,
            hora_checkout=hora_checkout,
            empleado_atiende=empleado_atiende,
            empleado_despide=empleado_despide,
            descripcion=descripcion,
        )
        now = datetime.now(timezone.utc)
        return cls(
            id=str(uuid4()),
            created_by_id=created_by_id,
            created_at=now,
            updated_at=now,
            **values,
        )

    def update_fields(self, **fields) -> None:
        current = {
            "fecha": self.fecha,
            "hotel": self.hotel,
            "huesped": self.huesped,
            "fecha_inicio": self.fecha_inicio,
            "fecha_fin": self.fecha_fin,
            "valor": self.valor,
            "habitacion": self.habitacion,
            "num_acompanantes": self.num_acompanantes,
            "pais": self.pais,
            "departamento": self.departamento,
            "ciudad": self.ciudad,
            "hora_checkin": self.hora_checkin,
            "hora_checkout": self.hora_checkout,
            "empleado_atiende": self.empleado_atiende,
            "empleado_despide": self.empleado_despide,
            "descripcion": self.descripcion,
        }
        current.update(fields)
        validated = validate_reservation_fields(**current)
        for key, value in validated.items():
            setattr(self, key, value)
        self.updated_at = datetime.now(timezone.utc)
