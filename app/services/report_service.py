from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import sessionmaker

from app.models.audit import AuditLog
from app.models.finance import AccountsPayable, AccountsReceivable, ContextType, Transaction
from app.repositories.report_repository import ReportRepository


@dataclass(slots=True)
class ReportSnapshot:
    income_total: Decimal
    expense_total: Decimal
    balance: Decimal
    expenses_by_category: list[tuple[str, Decimal]]
    incomes_by_category: list[tuple[str, Decimal]]
    open_payables: list[AccountsPayable]
    open_receivables: list[AccountsReceivable]
    transactions: list[Transaction]


class ReportService:
    def __init__(self, session_factory: sessionmaker) -> None:
        self.session_factory = session_factory

    def get_audit_logs(self, limit: int = 200) -> list[AuditLog]:
        with self.session_factory() as session:
            return ReportRepository(session).list_audit_logs(limit=limit)

    def build_snapshot(
        self,
        context: ContextType | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> ReportSnapshot:
        with self.session_factory() as session:
            repository = ReportRepository(session)
            summary = repository.get_transaction_summary(context=context, start_date=start_date, end_date=end_date)
            return ReportSnapshot(
                income_total=summary["income"],
                expense_total=summary["expense"],
                balance=summary["income"] - summary["expense"],
                expenses_by_category=repository.get_expenses_by_category(context=context),
                incomes_by_category=repository.get_incomes_by_category(context=context),
                open_payables=repository.list_open_payables(),
                open_receivables=repository.list_open_receivables(),
                transactions=repository.list_transactions(context=context),
            )
