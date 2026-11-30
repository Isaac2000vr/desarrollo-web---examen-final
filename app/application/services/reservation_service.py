from app.application.dtos.commands import CreateReservationCommand, UpdateReservationCommand
from app.application.dtos.queries import GetReservationQuery, ListReservationsQuery
from app.application.dtos.responses import ReservationDto
from app.application.mappers import reservation_to_dto
from app.domain.exceptions import ConflictError, NotFoundError
from app.domain.models import Reservation, User
from app.domain.policies import require_owner_or_admin
from app.domain.ports.reservation_repository import ReservationRepositoryPort


class ReservationService:
    def __init__(self, reservations: ReservationRepositoryPort) -> None:
        self._reservations = reservations

    def _ensure_available(
        self,
        *,
        hotel: str,
        habitacion: str,
        fecha_inicio,
        fecha_fin,
        exclude_id: str | None = None,
    ) -> None:
        if self._reservations.exists_overlap(
            hotel=hotel.strip(),
            habitacion=habitacion.strip(),
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            exclude_id=exclude_id,
        ):
            raise ConflictError(
                "La habitación ya está reservada en el hotel para las fechas indicadas."
            )

    def create(self, command: CreateReservationCommand, actor: User) -> ReservationDto:
        self._ensure_available(
            hotel=command.hotel,
            habitacion=command.habitacion,
            fecha_inicio=command.fecha_inicio,
            fecha_fin=command.fecha_fin,
        )

        reservation = Reservation.create(
            fecha=command.fecha,
            hotel=command.hotel,
            huesped=command.huesped,
            fecha_inicio=command.fecha_inicio,
            fecha_fin=command.fecha_fin,
            valor=command.valor,
            habitacion=command.habitacion,
            num_acompanantes=command.num_acompanantes,
            pais=command.pais,
            departamento=command.departamento,
            ciudad=command.ciudad,
            hora_checkin=command.hora_checkin,
            hora_checkout=command.hora_checkout,
            empleado_atiende=command.empleado_atiende,
            empleado_despide=command.empleado_despide,
            descripcion=command.descripcion,
            created_by_id=actor.id,
        )
        return reservation_to_dto(self._reservations.create(reservation))

    def get(self, query: GetReservationQuery, actor: User) -> ReservationDto:
        reservation = self._reservations.get_by_id(query.reservation_id)
        if reservation is None:
            raise NotFoundError("Reserva no encontrada.")
        require_owner_or_admin(actor, reservation.created_by_id)
        return reservation_to_dto(reservation)

    def list(self, query: ListReservationsQuery, actor: User) -> list[ReservationDto]:
        reservations = (
            self._reservations.list_all()
            if actor.is_admin
            else self._reservations.list_by_owner(actor.id)
        )
        return [reservation_to_dto(reservation) for reservation in reservations]

    def update(
        self,
        reservation_id: str,
        command: UpdateReservationCommand,
        actor: User,
    ) -> ReservationDto:
        reservation = self._reservations.get_by_id(reservation_id)
        if reservation is None:
            raise NotFoundError("Reserva no encontrada.")
        require_owner_or_admin(actor, reservation.created_by_id)

        self._ensure_available(
            hotel=command.hotel,
            habitacion=command.habitacion,
            fecha_inicio=command.fecha_inicio,
            fecha_fin=command.fecha_fin,
            exclude_id=reservation.id,
        )

        reservation.update_fields(
            fecha=command.fecha,
            hotel=command.hotel,
            huesped=command.huesped,
            fecha_inicio=command.fecha_inicio,
            fecha_fin=command.fecha_fin,
            valor=command.valor,
            habitacion=command.habitacion,
            num_acompanantes=command.num_acompanantes,
            pais=command.pais,
            departamento=command.departamento,
            ciudad=command.ciudad,
            hora_checkin=command.hora_checkin,
            hora_checkout=command.hora_checkout,
            empleado_atiende=command.empleado_atiende,
            empleado_despide=command.empleado_despide,
            descripcion=command.descripcion,
        )
        return reservation_to_dto(self._reservations.update(reservation))

    def delete(self, reservation_id: str, actor: User) -> None:
        reservation = self._reservations.get_by_id(reservation_id)
        if reservation is None:
            raise NotFoundError("Reserva no encontrada.")
        require_owner_or_admin(actor, reservation.created_by_id)
        self._reservations.delete(reservation.id)
