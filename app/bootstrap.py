import logging

from litestar import Litestar, get
from litestar.config.cors import CORSConfig
from litestar.datastructures import State
from litestar.openapi import OpenAPIConfig
from litestar.openapi.plugins import SwaggerRenderPlugin
from litestar.openapi.spec import Components, SecurityScheme

from app.adapters.output.persistence.database import Database
from app.adapters.output.persistence.seed import seed_admin
from app.common.config import Settings
from app.common.errors import EXCEPTION_HANDLERS
from app.common.security import Argon2PasswordHasher, JwtTokenProvider
from app.entrypoints.rest.v1.dependencies import DEPENDENCIES
from app.entrypoints.rest.v1.router import v1_router

logger = logging.getLogger(__name__)


@get("/", include_in_schema=False, sync_to_thread=False)
def root() -> dict[str, str]:
    return {"status": "ok", "docs": "/docs/swagger"}


@get("/health", tags=["Salud"], summary="Estado del servicio", sync_to_thread=False)
def health() -> dict[str, str]:
    return {"status": "ok"}


async def close_database(app: Litestar) -> None:
    app.state.db.dispose()


def create_app(settings: Settings | None = None) -> Litestar:
    settings = settings or Settings()

    if settings.is_production and settings.jwt_secret == "dev-only-secret-change-me":
        raise RuntimeError("Configure JWT_SECRET antes de ejecutar en producción.")

    database = Database(settings.database_url)
    database.create_all()

    password_hasher = Argon2PasswordHasher()
    token_provider = JwtTokenProvider(
        secret=settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
        expire_minutes=settings.jwt_expire_minutes,
    )

    try:
        seed_admin(database, settings, password_hasher)
    except Exception:
        logger.exception("No fue posible crear el administrador inicial.")
        raise

    openapi_config = OpenAPIConfig(
        title=settings.app_name,
        version="1.0.0",
        description=(
            "Backend de reservas de hotel con arquitectura hexagonal. "
            "Inicie sesión en `/api/v1/auth/login`, copie el `access_token` y "
            "pulse **Authorize** para enviarlo como Bearer en las rutas protegidas."
        ),
        path="/docs",
        render_plugins=[SwaggerRenderPlugin(path="/swagger")],
        root_schema_site="swagger",
        components=Components(
            security_schemes={
                "BearerAuth": SecurityScheme(
                    type="http",
                    scheme="bearer",
                    bearer_format="JWT",
                    description="Pegue únicamente el access_token devuelto por el login.",
                )
            }
        ),
    )

    return Litestar(
        route_handlers=[root, health, v1_router],
        dependencies=DEPENDENCIES,
        state=State(
            {
                "settings": settings,
                "db": database,
                "password_hasher": password_hasher,
                "token_provider": token_provider,
            }
        ),
        exception_handlers=EXCEPTION_HANDLERS,
        openapi_config=openapi_config,
        cors_config=CORSConfig(
            allow_origins=settings.cors_origin_list,
            allow_methods=["*"],
            allow_headers=["*"],
            allow_credentials=False,
        ),
        on_shutdown=[close_database],
        debug=settings.debug,
    )
