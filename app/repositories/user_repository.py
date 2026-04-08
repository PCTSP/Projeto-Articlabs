from __future__ import annotations

from sqlalchemy import select

from app.models.user import User
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository):
    def get_by_username(self, username: str) -> User | None:
        return self.session.scalar(select(User).where(User.username == username, User.deleted_at.is_(None)))
