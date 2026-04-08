from __future__ import annotations

from sqlalchemy import select

from app.models.finance import AccountsPayable
from app.repositories.base_repository import BaseRepository


class PayablesRepository(BaseRepository):
    def list_active(self) -> list[AccountsPayable]:
        statement = (
            select(AccountsPayable)
            .where(AccountsPayable.deleted_at.is_(None))
            .order_by(AccountsPayable.due_date.asc(), AccountsPayable.id.desc())
        )
        return list(self.session.scalars(statement))

    def get_by_id(self, payable_id: int) -> AccountsPayable | None:
        return self.session.get(AccountsPayable, payable_id)

    def add(self, payable: AccountsPayable) -> None:
        self.session.add(payable)
