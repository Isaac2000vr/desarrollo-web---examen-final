from datetime import date, datetime, time
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime | None = None


class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT que debe enviarse como Bearer token")
    token_type: str = Field("bearer", description="Tipo de token")
    expires_in: int = Field(..., description="Segundos de vigencia del token")
    user: UserResponse


class ReservationResponse(BaseModel):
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
    descripcion: str | None = None
    created_by_id: str
    created_at: datetime | None = None
    updated_at: datetime | None = None


class MessageResponse(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": {"detail": "Operación realizada"}})

    detail: str
