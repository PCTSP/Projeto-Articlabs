from __future__ import annotations

from decimal import Decimal
from typing import Any

from sqlalchemy import func, select

from app.models.finance import (
    AccountsPayable,
    AccountsReceivable,
    BankAccount,
    Category,
    ContextType,
    EntryDirection,
    Transaction,
)
from app.repositories.base_repository import BaseRepository


class DashboardRepository(BaseRepository):
    def get_balance_by_context(self, context: ContextType) -> Decimal:
        value = self.session.scalar(
            select(func.coalesce(func.sum(BankAccount.current_balance), 0)).where(
                BankAccount.context == context,
                BankAccount.deleted_at.is_(None),
                BankAccount.is_active.is_(True),
            )
        )
        return Decimal(value or 0)

    def get_account_count(self, context: ContextType) -> int:
        total = self.session.scalar(
            select(func.count(BankAccount.id)).where(
                BankAccount.context == context,
                BankAccount.deleted_at.is_(None),
                BankAccount.is_active.is_(True),
            )
        )
        return int(total or 0)

    def get_transaction_total(self, context: ContextType, direction: EntryDirection) -> Decimal:
        value = self.session.scalar(
            select(func.coalesce(func.sum(Transaction.amount), 0)).where(
                Transaction.context == context,
                Transaction.direction == direction,
                Transaction.deleted_at.is_(None),
            )
        )
        return Decimal(value or 0)

    def get_upcoming_payables(self, limit: int = 5) -> list[tuple[str, Decimal, Any]]:
        statement = (
            select(AccountsPayable.description, AccountsPayable.amount, AccountsPayable.due_date)
            .where(AccountsPayable.deleted_at.is_(None), AccountsPayable.status == "OPEN")
            .order_by(AccountsPayable.due_date.asc())
            .limit(limit)
        )
        return list(self.session.execute(statement).all())

    def get_upcoming_receivables(self, limit: int = 5) -> list[tuple[str, Decimal, Any]]:
        statement = (
            select(AccountsReceivable.description, AccountsReceivable.amount, AccountsReceivable.due_date)
            .where(AccountsReceivable.deleted_at.is_(None), AccountsReceivable.status == "OPEN")
            .order_by(AccountsReceivable.due_date.asc())
            .limit(limit)
        )
        return list(self.session.execute(statement).all())

    def get_recent_transactions(self, limit: int = 6) -> list[tuple[str, str, Decimal, Any, str | None, str | None]]:
        statement = (
            select(
                Transaction.description,
                Transaction.context,
                Transaction.amount,
                Transaction.transaction_date,
                BankAccount.name,
                Category.name,
            )
            .outerjoin(BankAccount, BankAccount.id == Transaction.bank_account_id)
            .outerjoin(Category, Category.id == Transaction.category_id)
            .where(Transaction.deleted_at.is_(None))
            .order_by(Transaction.transaction_date.desc(), Transaction.id.desc())
            .limit(limit)
        )
        return [
            (description, context.value, amount, transaction_date, account_name, category_name)
            for description, context, amount, transaction_date, account_name, category_name in self.session.execute(statement).all()
        ]
