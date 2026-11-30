from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.adapters.output.persistence.mappers import (
    to_domain_reservation,
    to_orm_reservation,
)
from app.adapters.output.persistence.orm_models import ReservationModel
from app.domain.exceptions import NotFoundError
from app.domain.models import Reservation
from app.domain.ports.reservation_repository import ReservationRepositoryPort


class SqlAlchemyReservationRepository(ReservationRepositoryPort):
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, reservation_id: str) -> Reservation | None:
        model = self._session.get(ReservationModel, reservation_id)
        return to_domain_reservation(model) if model is not None else None

    def list_all(self) -> list[Reservation]:
        models = self._session.scalars(
            select(ReservationModel).order_by(ReservationModel.fecha_inicio.desc())
        ).all()
        return [to_domain_reservation(model) for model in models]

    def list_by_owner(self, owner_id: str) -> list[Reservation]:
        models = self._session.scalars(
            select(ReservationModel)
            .where(ReservationModel.created_by_id == owner_id)
            .order_by(ReservationModel.fecha_inicio.desc())
        ).all()
        return [to_domain_reservation(model) for model in models]

    def create(self, reservation: Reservation) -> Reservation:
        model = to_orm_reservation(reservation)
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return to_domain_reservation(model)

    def update(self, reservation: Reservation) -> Reservation:
        model = self._session.get(ReservationModel, reservation.id)
        if model is None:
            raise NotFoundError("Reserva no encontrada.")

        model.fecha = reservation.fecha
        model.hotel = reservation.hotel
        model.huesped = reservation.huesped
        model.fecha_inicio = reservation.fecha_inicio
        model.fecha_fin = reservation.fecha_fin
        model.valor = reservation.valor
        model.habitacion = reservation.habitacion
        model.num_acompanantes = reservation.num_acompanantes
        model.pais = reservation.pais
        model.departamento = reservation.departamento
        model.ciudad = reservation.ciudad
        model.hora_checkin = reservation.hora_checkin
        model.hora_checkout = reservation.hora_checkout
        model.empleado_atiende = reservation.empleado_atiende
        model.empleado_despide = reservation.empleado_despide
        model.descripcion = reservation.descripcion
        model.updated_at = reservation.updated_at

        self._session.commit()
        self._session.refresh(model)
        return to_domain_reservation(model)

    def delete(self, reservation_id: str) -> None:
        model = self._session.get(ReservationModel, reservation_id)
        if model is None:
            return
        self._session.delete(model)
        self._session.commit()

    def exists_overlap(
        self,
        *,
        hotel: str,
        habitacion: str,
        fecha_inicio: date,
        fecha_fin: date,
        exclude_id: str | None = None,
    ) -> bool:
        statement = (
            select(ReservationModel.id)
            .where(func.lower(ReservationModel.hotel) == hotel.strip().lower())
            .where(func.lower(ReservationModel.habitacion) == habitacion.strip().lower())
            .where(ReservationModel.fecha_inicio <= fecha_fin)
            .where(ReservationModel.fecha_fin >= fecha_inicio)
        )
        if exclude_id is not None:
            statement = statement.where(ReservationModel.id != exclude_id)

        return self._session.scalar(statement.limit(1)) is not None
