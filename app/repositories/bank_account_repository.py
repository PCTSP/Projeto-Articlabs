from __future__ import annotations

from sqlalchemy import select

from app.models.finance import BankAccount
from app.repositories.base_repository import BaseRepository


class BankAccountRepository(BaseRepository):
    def list_active(self) -> list[BankAccount]:
        statement = (
            select(BankAccount)
            .where(BankAccount.deleted_at.is_(None))
            .order_by(BankAccount.context.asc(), BankAccount.name.asc())
        )
        return list(self.session.scalars(statement))

    def get_by_id(self, account_id: int) -> BankAccount | None:
        return self.session.get(BankAccount, account_id)

    def add(self, account: BankAccount) -> None:
        self.session.add(account)
