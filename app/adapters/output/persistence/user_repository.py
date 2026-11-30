from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.adapters.output.persistence.mappers import to_domain_user, to_orm_user
from app.adapters.output.persistence.orm_models import UserModel
from app.domain.constants import Role
from app.domain.exceptions import ConflictError, NotFoundError
from app.domain.models import User
from app.domain.ports.user_repository import UserRepositoryPort


class SqlAlchemyUserRepository(UserRepositoryPort):
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, user_id: str) -> User | None:
        model = self._session.get(UserModel, user_id)
        return to_domain_user(model) if model is not None else None

    def get_by_email(self, email: str) -> User | None:
        model = self._session.scalar(
            select(UserModel).where(func.lower(UserModel.email) == email.strip().lower())
        )
        return to_domain_user(model) if model is not None else None

    def list_all(self) -> list[User]:
        models = self._session.scalars(select(UserModel).order_by(UserModel.name)).all()
        return [to_domain_user(model) for model in models]

    def create(self, user: User) -> User:
        model = to_orm_user(user)
        self._session.add(model)
        try:
            self._session.commit()
        except IntegrityError as exc:
            self._session.rollback()
            raise ConflictError("Ya existe un usuario con ese correo electrónico.") from exc
        self._session.refresh(model)
        return to_domain_user(model)

    def update(self, user: User) -> User:
        model = self._session.get(UserModel, user.id)
        if model is None:
            raise NotFoundError("Usuario no encontrado.")

        model.name = user.name
        model.email = user.email
        model.password_hash = user.password_hash
        model.role = user.role.value
        model.is_active = user.is_active

        try:
            self._session.commit()
        except IntegrityError as exc:
            self._session.rollback()
            raise ConflictError("Ya existe un usuario con ese correo electrónico.") from exc
        self._session.refresh(model)
        return to_domain_user(model)

    def delete(self, user_id: str) -> None:
        model = self._session.get(UserModel, user_id)
        if model is None:
            return
        self._session.delete(model)
        self._session.commit()

    def count_admins(self) -> int:
        total = self._session.scalar(
            select(func.count())
            .select_from(UserModel)
            .where(UserModel.role == Role.ADMIN.value)
        )
        return int(total or 0)
