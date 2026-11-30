from datetime import date, datetime, time
from decimal import Decimal

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.adapters.output.persistence.base import Base


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="user")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    reservations: Mapped[list["ReservationModel"]] = relationship(
        back_populates="created_by",
        cascade="all, delete-orphan",
    )


class ReservationModel(Base):
    __tablename__ = "reservations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    hotel: Mapped[str] = mapped_column(String(120), nullable=False)
    huesped: Mapped[str] = mapped_column(String(120), nullable=False)
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_fin: Mapped[date] = mapped_column(Date, nullable=False)
    valor: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    habitacion: Mapped[str] = mapped_column(String(30), nullable=False)
    num_acompanantes: Mapped[int] = mapped_column(Integer, nullable=False)
    pais: Mapped[str] = mapped_column(String(80), nullable=False)
    departamento: Mapped[str] = mapped_column(String(80), nullable=False)
    ciudad: Mapped[str] = mapped_column(String(80), nullable=False)
    hora_checkin: Mapped[time] = mapped_column(Time, nullable=False)
    hora_checkout: Mapped[time] = mapped_column(Time, nullable=False)
    empleado_atiende: Mapped[str] = mapped_column(String(120), nullable=False)
    empleado_despide: Mapped[str] = mapped_column(String(120), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_by_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    created_by: Mapped[UserModel] = relationship(back_populates="reservations")
