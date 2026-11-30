from datetime import date, time
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "admin@ejemplo.com",
                "password": "SuClaveSegura123",
            }
        }
    )

    email: str = Field(..., description="Correo registrado del usuario", examples=["admin@ejemplo.com"])
    password: str = Field(..., description="Contraseña del usuario", examples=["SuClaveSegura123"])


class CreateUserRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120, description="Nombre completo")
    email: str = Field(..., description="Correo único del usuario")
    password: str = Field(..., min_length=8, max_length=128, description="Contraseña en texto plano; se guarda hasheada")
    role: Literal["admin", "user"] = Field("user", description="Rol del usuario")


class UpdateUserRequest(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=120)
    email: str | None = Field(None, description="Nuevo correo único")
    password: str | None = Field(None, min_length=8, max_length=128)
    role: Literal["admin", "user"] | None = Field(None, description="Solo un administrador puede cambiarlo")
    is_active: bool | None = Field(None, description="Solo un administrador puede cambiarlo")


class CreateReservationRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "fecha": "2026-11-30",
                "hotel": "Hotel Caribe",
                "huesped": "María Pérez",
                "fecha_inicio": "2026-12-10",
                "fecha_fin": "2026-12-15",
                "valor": 1250000.50,
                "habitacion": "A-302",
                "num_acompanantes": 2,
                "pais": "Colombia",
                "departamento": "Bolívar",
                "ciudad": "Cartagena",
                "hora_checkin": "15:00:00",
                "hora_checkout": "11:00:00",
                "empleado_atiende": "Carlos Gómez",
                "empleado_despide": "Laura Díaz",
                "descripcion": "Reserva con vista al mar",
            }
        }
    )

    fecha: date = Field(..., description="Fecha en que se registra la reserva")
    hotel: str = Field(..., min_length=1, max_length=120)
    huesped: str = Field(..., min_length=1, max_length=120)
    fecha_inicio: date = Field(..., description="Fecha de inicio de la estadía")
    fecha_fin: date = Field(..., description="Fecha de fin de la estadía")
    valor: Decimal = Field(..., ge=0, description="Valor total de la reserva")
    habitacion: str = Field(..., min_length=1, max_length=30)
    num_acompanantes: int = Field(..., ge=0)
    pais: str = Field(..., min_length=1, max_length=80)
    departamento: str = Field(..., min_length=1, max_length=80)
    ciudad: str = Field(..., min_length=1, max_length=80)
    hora_checkin: time = Field(..., description="Hora de check-in")
    hora_checkout: time = Field(..., description="Hora de check-out")
    empleado_atiende: str = Field(..., min_length=1, max_length=120)
    empleado_despide: str = Field(..., min_length=1, max_length=120)
    descripcion: str | None = Field(None, max_length=500)


class UpdateReservationRequest(CreateReservationRequest):
    """En PUT se envían todos los campos de la reserva."""
