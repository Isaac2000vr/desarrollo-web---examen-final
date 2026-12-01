from litestar import Controller, delete, get, post, put

from app.application.dtos.queries import (
    GetReservationQuery,
    GetUserQuery,
    ListReservationsQuery,
    ListUsersQuery,
)
from app.application.services.auth_service import AuthService
from app.application.services.reservation_service import ReservationService
from app.application.services.user_service import UserService
from app.domain.models import User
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
from app.entrypoints.rest.v1.mappers import (
    to_create_reservation_command,
    to_create_user_command,
    to_login_command,
    to_reservation_response,
    to_token_response,
    to_update_reservation_command,
    to_update_user_command,
    to_user_response,
)

BEARER_SECURITY = [{"BearerAuth": []}]


class AuthController(Controller):
    tags = ["Autenticación"]

    @post(
        "/auth/login",
        summary="Iniciar sesión",
        description="Valida las credenciales y devuelve un JWT para usar en las rutas protegidas.",
        status_code=200,
        sync_to_thread=False,
    )
    def login(self, data: LoginRequestDto, auth_service: AuthService) -> TokenResponse:
        result = auth_service.login(to_login_command(data))
        return to_token_response(result)

    @get(
        "/auth/me",
        summary="Perfil autenticado",
        description="Devuelve el usuario dueño del JWT enviado en el header Authorization.",
        security=BEARER_SECURITY,
        sync_to_thread=False,
    )
    def me(self, current_user: User) -> UserResponse:
        from app.application.mappers import user_to_dto

        return to_user_response(user_to_dto(current_user))


class UsersController(Controller):
    tags = ["Usuarios"]

    @post(
        "/users",
        summary="Crear usuario",
        description="Solo administradores. La contraseña se guarda como hash y no se devuelve.",
        status_code=201,
        security=BEARER_SECURITY,
        sync_to_thread=False,
    )
    def create_user(
        self,
        data: CreateUserRequestDto,
        current_user: User,
        user_service: UserService,
    ) -> UserResponse:
        result = user_service.create(to_create_user_command(data), current_user)
        return to_user_response(result)

    @get(
        "/users",
        summary="Listar usuarios",
        description="Solo administradores.",
        security=BEARER_SECURITY,
        sync_to_thread=False,
    )
    def list_users(self, current_user: User, user_service: UserService) -> list[UserResponse]:
        result = user_service.list(ListUsersQuery(), current_user)
        return [to_user_response(user) for user in result]

    @get(
        "/users/{user_id:str}",
        summary="Consultar usuario",
        description="Un administrador puede consultar cualquiera; un usuario común solo su propio perfil.",
        security=BEARER_SECURITY,
        sync_to_thread=False,
    )
    def get_user(
        self,
        user_id: str,
        current_user: User,
        user_service: UserService,
    ) -> UserResponse:
        result = user_service.get(GetUserQuery(user_id=user_id), current_user)
        return to_user_response(result)

    @put(
        "/users/{user_id:str}",
        summary="Actualizar usuario",
        description="Un administrador puede actualizar cualquiera; un usuario común solo su perfil y sin cambiar rol o estado.",
        security=BEARER_SECURITY,
        sync_to_thread=False,
    )
    def update_user(
        self,
        user_id: str,
        data: UpdateUserRequestDto,
        current_user: User,
        user_service: UserService,
    ) -> UserResponse:
        result = user_service.update(
            user_id,
            to_update_user_command(data),
            current_user,
        )
        return to_user_response(result)

    @delete(
        "/users/{user_id:str}",
        summary="Eliminar usuario",
        description="Solo administradores. No se permite eliminar el propio usuario ni al último administrador.",
        status_code=204,
        response_description="Usuario eliminado",
        security=BEARER_SECURITY,
        sync_to_thread=False,
    )
    def delete_user(
        self,
        user_id: str,
        current_user: User,
        user_service: UserService,
    ) -> None:
        user_service.delete(user_id, current_user)


class ReservationsController(Controller):
    tags = ["Reservas de hotel"]

    @post(
        "/reservations",
        summary="Crear reserva",
        description="Cualquier usuario autenticado. La reserva queda asociada al usuario del JWT.",
        status_code=201,
        security=BEARER_SECURITY,
        sync_to_thread=False,
    )
    def create_reservation(
        self,
        data: CreateReservationRequestDto,
        current_user: User,
        reservation_service: ReservationService,
    ) -> ReservationResponse:
        result = reservation_service.create(
            to_create_reservation_command(data),
            current_user,
        )
        return to_reservation_response(result)

    @get(
        "/reservations",
        summary="Listar reservas",
        description="Un administrador ve todas; un usuario común solo las suyas.",
        security=BEARER_SECURITY,
        sync_to_thread=False,
    )
    def list_reservations(
        self,
        current_user: User,
        reservation_service: ReservationService,
    ) -> list[ReservationResponse]:
        result = reservation_service.list(ListReservationsQuery(), current_user)
        return [to_reservation_response(reservation) for reservation in result]

    @get(
        "/reservations/{reservation_id:str}",
        summary="Consultar reserva",
        description="El dueño de la reserva o un administrador.",
        security=BEARER_SECURITY,
        sync_to_thread=False,
    )
    def get_reservation(
        self,
        reservation_id: str,
        current_user: User,
        reservation_service: ReservationService,
    ) -> ReservationResponse:
        result = reservation_service.get(
            GetReservationQuery(reservation_id=reservation_id),
            current_user,
        )
        return to_reservation_response(result)

    @put(
        "/reservations/{reservation_id:str}",
        summary="Actualizar reserva",
        description="El dueño de la reserva o un administrador. Se envían todos los campos.",
        security=BEARER_SECURITY,
        sync_to_thread=False,
    )
    def update_reservation(
        self,
        reservation_id: str,
        data: UpdateReservationRequestDto,
        current_user: User,
        reservation_service: ReservationService,
    ) -> ReservationResponse:
        result = reservation_service.update(
            reservation_id,
            to_update_reservation_command(data),
            current_user,
        )
        return to_reservation_response(result)

    @delete(
        "/reservations/{reservation_id:str}",
        summary="Eliminar reserva",
        description="El dueño de la reserva o un administrador.",
        status_code=204,
        response_description="Reserva eliminada",
        security=BEARER_SECURITY,
        sync_to_thread=False,
    )
    def delete_reservation(
        self,
        reservation_id: str,
        current_user: User,
        reservation_service: ReservationService,
    ) -> None:
        reservation_service.delete(reservation_id, current_user)
