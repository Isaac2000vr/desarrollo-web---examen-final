from app.application.dtos.responses import AuthDto, ReservationDto, UserDto
from app.domain.models import Reservation, User


def user_to_dto(user: User) -> UserDto:
    return UserDto(
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role.value,
        is_active=user.is_active,
        created_at=user.created_at,
    )


def reservation_to_dto(reservation: Reservation) -> ReservationDto:
    return ReservationDto(
        id=reservation.id,
        fecha=reservation.fecha,
        hotel=reservation.hotel,
        huesped=reservation.huesped,
        fecha_inicio=reservation.fecha_inicio,
        fecha_fin=reservation.fecha_fin,
        valor=reservation.valor,
        habitacion=reservation.habitacion,
        num_acompanantes=reservation.num_acompanantes,
        pais=reservation.pais,
        departamento=reservation.departamento,
        ciudad=reservation.ciudad,
        hora_checkin=reservation.hora_checkin,
        hora_checkout=reservation.hora_checkout,
        empleado_atiende=reservation.empleado_atiende,
        empleado_despide=reservation.empleado_despide,
        descripcion=reservation.descripcion,
        created_by_id=reservation.created_by_id,
        created_at=reservation.created_at,
        updated_at=reservation.updated_at,
    )


def auth_to_dto(access_token: str, token_type: str, expires_in: int, user: User) -> AuthDto:
    return AuthDto(
        access_token=access_token,
        token_type=token_type,
        expires_in=expires_in,
        user=user_to_dto(user),
    )
