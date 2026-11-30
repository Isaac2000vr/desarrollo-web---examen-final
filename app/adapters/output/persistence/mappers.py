from app.adapters.output.persistence.orm_models import ReservationModel, UserModel
from app.domain.constants import Role
from app.domain.models import Reservation, User


def to_domain_user(model: UserModel) -> User:
    return User(
        id=model.id,
        name=model.name,
        email=model.email,
        password_hash=model.password_hash,
        role=Role(model.role),
        is_active=model.is_active,
        created_at=model.created_at,
    )


def to_orm_user(user: User) -> UserModel:
    return UserModel(
        id=user.id,
        name=user.name,
        email=user.email,
        password_hash=user.password_hash,
        role=user.role.value,
        is_active=user.is_active,
        created_at=user.created_at,
    )


def to_domain_reservation(model: ReservationModel) -> Reservation:
    return Reservation(
        id=model.id,
        fecha=model.fecha,
        hotel=model.hotel,
        huesped=model.huesped,
        fecha_inicio=model.fecha_inicio,
        fecha_fin=model.fecha_fin,
        valor=model.valor,
        habitacion=model.habitacion,
        num_acompanantes=model.num_acompanantes,
        pais=model.pais,
        departamento=model.departamento,
        ciudad=model.ciudad,
        hora_checkin=model.hora_checkin,
        hora_checkout=model.hora_checkout,
        empleado_atiende=model.empleado_atiende,
        empleado_despide=model.empleado_despide,
        descripcion=model.descripcion,
        created_by_id=model.created_by_id,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def to_orm_reservation(reservation: Reservation) -> ReservationModel:
    return ReservationModel(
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
