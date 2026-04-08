from __future__ import annotations

from sqlalchemy import select

from app.models.finance import Category
from app.repositories.base_repository import BaseRepository


class CategoryRepository(BaseRepository):
    def list_active(self) -> list[Category]:
        statement = (
            select(Category)
            .where(Category.deleted_at.is_(None))
            .order_by(Category.context.asc(), Category.direction.asc(), Category.name.asc())
        )
        return list(self.session.scalars(statement))

    def get_by_id(self, category_id: int) -> Category | None:
        return self.session.get(Category, category_id)

    def add(self, category: Category) -> None:
        self.session.add(category)
