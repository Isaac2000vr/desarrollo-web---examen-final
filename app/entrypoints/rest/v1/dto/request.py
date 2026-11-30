"""DTOs de request del punto de entrada REST v1.

Heredan las validaciones de los DTO de la capa de aplicación para no duplicar
reglas de formato entre capas.
"""

from app.application.dtos.requests import (
    CreateReservationRequest,
    CreateUserRequest,
    LoginRequest,
    UpdateReservationRequest,
    UpdateUserRequest,
)


class LoginRequestDto(LoginRequest):
    pass


class CreateUserRequestDto(CreateUserRequest):
    pass


class UpdateUserRequestDto(UpdateUserRequest):
    pass


class CreateReservationRequestDto(CreateReservationRequest):
    pass


class UpdateReservationRequestDto(UpdateReservationRequest):
    pass
