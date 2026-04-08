from __future__ import annotations

from sqlalchemy import select

from app.models.finance import Transaction
from app.repositories.base_repository import BaseRepository


class TransactionRepository(BaseRepository):
    def list_active(self) -> list[Transaction]:
        statement = (
            select(Transaction)
            .where(Transaction.deleted_at.is_(None))
            .order_by(Transaction.transaction_date.desc(), Transaction.id.desc())
        )
        return list(self.session.scalars(statement))

    def get_by_id(self, transaction_id: int) -> Transaction | None:
        return self.session.get(Transaction, transaction_id)

    def add(self, transaction: Transaction) -> None:
        self.session.add(transaction)
