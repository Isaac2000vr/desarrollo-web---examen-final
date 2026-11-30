from datetime import date
from typing import Protocol

from app.domain.models import Reservation


class ReservationRepositoryPort(Protocol):
    """Contrato de persistencia para reservas de hotel."""

    def get_by_id(self, reservation_id: str) -> Reservation | None: ...

    def list_all(self) -> list[Reservation]: ...

    def list_by_owner(self, owner_id: str) -> list[Reservation]: ...

    def create(self, reservation: Reservation) -> Reservation: ...

    def update(self, reservation: Reservation) -> Reservation: ...

    def delete(self, reservation_id: str) -> None: ...

    def exists_overlap(
        self,
        *,
        hotel: str,
        habitacion: str,
        fecha_inicio: date,
        fecha_fin: date,
        exclude_id: str | None = None,
    ) -> bool: ...
