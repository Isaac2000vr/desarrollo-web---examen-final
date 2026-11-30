from litestar import Router

from app.entrypoints.rest.v1.controllers import (
    AuthController,
    ReservationsController,
    UsersController,
)

v1_router = Router(
    path="/api/v1",
    route_handlers=[AuthController, UsersController, ReservationsController],
    tags=["API v1"],
)
