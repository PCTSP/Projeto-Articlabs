from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.settings import AppSetting
from app.models.user import Role, User
from app.repositories.base_repository import BaseRepository


class SettingsRepository(BaseRepository):
    def list_users(self) -> list[User]:
        statement = (
            select(User)
            .options(selectinload(User.role))
            .where(User.deleted_at.is_(None))
            .order_by(User.username.asc())
        )
        return list(self.session.scalars(statement))

    def get_user_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def add_user(self, user: User) -> None:
        self.session.add(user)

    def list_roles(self) -> list[Role]:
        statement = select(Role).where(Role.is_active.is_(True)).order_by(Role.name.asc())
        return list(self.session.scalars(statement))

    def list_settings(self) -> list[AppSetting]:
        statement = select(AppSetting).order_by(AppSetting.key.asc())
        return list(self.session.scalars(statement))

    def get_setting_by_key(self, key: str) -> AppSetting | None:
        statement = select(AppSetting).where(AppSetting.key == key)
        return self.session.scalar(statement)

    def add_setting(self, setting: AppSetting) -> None:
        self.session.add(setting)
