from __future__ import annotations

from sqlalchemy import select

from app.models.finance import AccountsReceivable
from app.repositories.base_repository import BaseRepository


class ReceivablesRepository(BaseRepository):
    def list_active(self) -> list[AccountsReceivable]:
        statement = (
            select(AccountsReceivable)
            .where(AccountsReceivable.deleted_at.is_(None))
            .order_by(AccountsReceivable.due_date.asc(), AccountsReceivable.id.desc())
        )
        return list(self.session.scalars(statement))

    def get_by_id(self, receivable_id: int) -> AccountsReceivable | None:
        return self.session.get(AccountsReceivable, receivable_id)

    def add(self, receivable: AccountsReceivable) -> None:
        self.session.add(receivable)
