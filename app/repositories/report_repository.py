from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import func, select

from app.models.audit import AuditLog
from app.models.finance import AccountsPayable, AccountsReceivable, Category, ContextType, EntryDirection, Transaction
from app.repositories.base_repository import BaseRepository


class ReportRepository(BaseRepository):
    def list_audit_logs(self, limit: int = 200) -> list[AuditLog]:
        statement = select(AuditLog).order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(limit)
        return list(self.session.scalars(statement))

    def get_transaction_summary(
        self,
        context: ContextType | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Decimal]:
        income_query = select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.deleted_at.is_(None),
            Transaction.direction == EntryDirection.INCOME,
        )
        expense_query = select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.deleted_at.is_(None),
            Transaction.direction == EntryDirection.EXPENSE,
        )

        if context is not None:
            income_query = income_query.where(Transaction.context == context)
            expense_query = expense_query.where(Transaction.context == context)
        if start_date is not None:
            income_query = income_query.where(Transaction.transaction_date >= start_date)
            expense_query = expense_query.where(Transaction.transaction_date >= start_date)
        if end_date is not None:
            income_query = income_query.where(Transaction.transaction_date <= end_date)
            expense_query = expense_query.where(Transaction.transaction_date <= end_date)

        return {
            "income": Decimal(self.session.scalar(income_query) or 0),
            "expense": Decimal(self.session.scalar(expense_query) or 0),
        }

    def get_expenses_by_category(self, context: ContextType | None = None) -> list[tuple[str, Decimal]]:
        statement = (
            select(Category.name, func.coalesce(func.sum(Transaction.amount), 0))
            .join(Transaction, Transaction.category_id == Category.id)
            .where(
                Transaction.deleted_at.is_(None),
                Transaction.direction == EntryDirection.EXPENSE,
                Category.deleted_at.is_(None),
            )
            .group_by(Category.name)
            .order_by(func.sum(Transaction.amount).desc())
        )
        if context is not None:
            statement = statement.where(Transaction.context == context)
        return [(name, Decimal(total or 0)) for name, total in self.session.execute(statement).all()]

    def get_incomes_by_category(self, context: ContextType | None = None) -> list[tuple[str, Decimal]]:
        statement = (
            select(Category.name, func.coalesce(func.sum(Transaction.amount), 0))
            .join(Transaction, Transaction.category_id == Category.id)
            .where(
                Transaction.deleted_at.is_(None),
                Transaction.direction == EntryDirection.INCOME,
                Category.deleted_at.is_(None),
            )
            .group_by(Category.name)
            .order_by(func.sum(Transaction.amount).desc())
        )
        if context is not None:
            statement = statement.where(Transaction.context == context)
        return [(name, Decimal(total or 0)) for name, total in self.session.execute(statement).all()]

    def list_open_payables(self) -> list[AccountsPayable]:
        statement = (
            select(AccountsPayable)
            .where(AccountsPayable.deleted_at.is_(None), AccountsPayable.status == "OPEN")
            .order_by(AccountsPayable.due_date.asc())
        )
        return list(self.session.scalars(statement))

    def list_open_receivables(self) -> list[AccountsReceivable]:
        statement = (
            select(AccountsReceivable)
            .where(AccountsReceivable.deleted_at.is_(None), AccountsReceivable.status == "OPEN")
            .order_by(AccountsReceivable.due_date.asc())
        )
        return list(self.session.scalars(statement))

    def list_transactions(self, context: ContextType | None = None) -> list[Transaction]:
        statement = (
            select(Transaction)
            .where(Transaction.deleted_at.is_(None))
            .order_by(Transaction.transaction_date.desc(), Transaction.id.desc())
        )
        if context is not None:
            statement = statement.where(Transaction.context == context)
        return list(self.session.scalars(statement))
