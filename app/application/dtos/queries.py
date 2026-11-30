from dataclasses import dataclass


@dataclass(frozen=True)
class GetUserQuery:
    user_id: str


@dataclass(frozen=True)
class ListUsersQuery:
    pass


@dataclass(frozen=True)
class GetReservationQuery:
    reservation_id: str


@dataclass(frozen=True)
class ListReservationsQuery:
    pass
