import logging

from app.adapters.output.persistence.database import Database
from app.adapters.output.persistence.user_repository import SqlAlchemyUserRepository
from app.common.config import Settings
from app.domain.constants import Role
from app.domain.models import User
from app.domain.value_objects import Email, Password

logger = logging.getLogger(__name__)


def seed_admin(
    database: Database,
    settings: Settings,
    password_hasher,
) -> bool:
    """Crea el administrador inicial si las variables de entorno están definidas."""
    if not settings.admin_email.strip() or not settings.admin_password:
        logger.warning(
            "No se creó administrador inicial: configure ADMIN_EMAIL y ADMIN_PASSWORD."
        )
        return False

    email = Email(settings.admin_email).value
    password = Password(settings.admin_password).value

    with database.session_factory() as session:
        repository = SqlAlchemyUserRepository(session)
        if repository.get_by_email(email) is not None:
            logger.info("El administrador %s ya existe; no se modifica.", email)
            return False

        admin = User.create(
            name=settings.admin_name,
            email=email,
            password_hash=password_hasher.hash(password),
            role=Role.ADMIN,
        )
        repository.create(admin)
        logger.info("Administrador inicial creado: %s", email)
        return True
