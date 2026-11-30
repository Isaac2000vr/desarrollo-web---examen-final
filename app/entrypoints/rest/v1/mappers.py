from app.application.dtos.commands import (
    CreateReservationCommand,
    CreateUserCommand,
    LoginCommand,
    UpdateReservationCommand,
    UpdateUserCommand,
)
from app.application.dtos.responses import AuthDto, ReservationDto, UserDto
from app.entrypoints.rest.v1.dto.request import (
    CreateReservationRequestDto,
    CreateUserRequestDto,
    LoginRequestDto,
    UpdateReservationRequestDto,
    UpdateUserRequestDto,
)
from app.entrypoints.rest.v1.dto.response import (
    ReservationResponse,
    TokenResponse,
    UserResponse,
)


def to_login_command(data: LoginRequestDto) -> LoginCommand:
    return LoginCommand(email=data.email, password=data.password)


def to_create_user_command(data: CreateUserRequestDto) -> CreateUserCommand:
    return CreateUserCommand(
        name=data.name,
        email=data.email,
        password=data.password,
        role=data.role,
    )


def to_update_user_command(data: UpdateUserRequestDto) -> UpdateUserCommand:
    return UpdateUserCommand(
        name=data.name,
        email=data.email,
        password=data.password,
        role=data.role,
        is_active=data.is_active,
    )


def to_create_reservation_command(
    data: CreateReservationRequestDto,
) -> CreateReservationCommand:
    return CreateReservationCommand(
        fecha=data.fecha,
        hotel=data.hotel,
        huesped=data.huesped,
        fecha_inicio=data.fecha_inicio,
        fecha_fin=data.fecha_fin,
        valor=data.valor,
        habitacion=data.habitacion,
        num_acompanantes=data.num_acompanantes,
        pais=data.pais,
        departamento=data.departamento,
        ciudad=data.ciudad,
        hora_checkin=data.hora_checkin,
        hora_checkout=data.hora_checkout,
        empleado_atiende=data.empleado_atiende,
        empleado_despide=data.empleado_despide,
        descripcion=data.descripcion,
    )


def to_update_reservation_command(
    data: UpdateReservationRequestDto,
) -> UpdateReservationCommand:
    return UpdateReservationCommand(
        fecha=data.fecha,
        hotel=data.hotel,
        huesped=data.huesped,
        fecha_inicio=data.fecha_inicio,
        fecha_fin=data.fecha_fin,
        valor=data.valor,
        habitacion=data.habitacion,
        num_acompanantes=data.num_acompanantes,
        pais=data.pais,
        departamento=data.departamento,
        ciudad=data.ciudad,
        hora_checkin=data.hora_checkin,
        hora_checkout=data.hora_checkout,
        empleado_atiende=data.empleado_atiende,
        empleado_despide=data.empleado_despide,
        descripcion=data.descripcion,
    )


def to_user_response(dto: UserDto) -> UserResponse:
    return UserResponse(
        id=dto.id,
        name=dto.name,
        email=dto.email,
        role=dto.role,
        is_active=dto.is_active,
        created_at=dto.created_at,
    )


def to_reservation_response(dto: ReservationDto) -> ReservationResponse:
    return ReservationResponse(
        id=dto.id,
        fecha=dto.fecha,
        hotel=dto.hotel,
        huesped=dto.huesped,
        fecha_inicio=dto.fecha_inicio,
        fecha_fin=dto.fecha_fin,
        valor=dto.valor,
        habitacion=dto.habitacion,
        num_acompanantes=dto.num_acompanantes,
        pais=dto.pais,
        departamento=dto.departamento,
        ciudad=dto.ciudad,
        hora_checkin=dto.hora_checkin,
        hora_checkout=dto.hora_checkout,
        empleado_atiende=dto.empleado_atiende,
        empleado_despide=dto.empleado_despide,
        descripcion=dto.descripcion,
        created_by_id=dto.created_by_id,
        created_at=dto.created_at,
        updated_at=dto.updated_at,
    )


def to_token_response(dto: AuthDto) -> TokenResponse:
    return TokenResponse(
        access_token=dto.access_token,
        token_type=dto.token_type,
        expires_in=dto.expires_in,
        user=to_user_response(dto.user),
    )
