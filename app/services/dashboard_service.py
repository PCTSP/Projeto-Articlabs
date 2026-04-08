from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from datetime import date

from sqlalchemy.orm import sessionmaker

from app.models.finance import ContextType, EntryDirection
from app.repositories.dashboard_repository import DashboardRepository


@dataclass(slots=True)
class DashboardUpcomingItem:
    description: str
    amount: Decimal
    due_date: date


@dataclass(slots=True)
class DashboardRecentTransaction:
    description: str
    context: str
    amount: Decimal
    transaction_date: date
    account_name: str | None
    category_name: str | None


@dataclass(slots=True)
class DashboardSnapshot:
    company_balance: Decimal
    personal_balance: Decimal
    company_accounts: int
    personal_accounts: int
    company_income: Decimal
    company_expense: Decimal
    personal_income: Decimal
    personal_expense: Decimal
    upcoming_payables: list[DashboardUpcomingItem]
    upcoming_receivables: list[DashboardUpcomingItem]
    recent_transactions: list[DashboardRecentTransaction]

    @property
    def consolidated_balance(self) -> Decimal:
        return self.company_balance + self.personal_balance


class DashboardService:
    def __init__(self, session_factory: sessionmaker) -> None:
        self.session_factory = session_factory

    def get_snapshot(self) -> DashboardSnapshot:
        with self.session_factory() as session:
            repository = DashboardRepository(session)
            return DashboardSnapshot(
                company_balance=repository.get_balance_by_context(ContextType.COMPANY),
                personal_balance=repository.get_balance_by_context(ContextType.PERSONAL),
                company_accounts=repository.get_account_count(ContextType.COMPANY),
                personal_accounts=repository.get_account_count(ContextType.PERSONAL),
                company_income=repository.get_transaction_total(ContextType.COMPANY, EntryDirection.INCOME),
                company_expense=repository.get_transaction_total(ContextType.COMPANY, EntryDirection.EXPENSE),
                personal_income=repository.get_transaction_total(ContextType.PERSONAL, EntryDirection.INCOME),
                personal_expense=repository.get_transaction_total(ContextType.PERSONAL, EntryDirection.EXPENSE),
                upcoming_payables=[
                    DashboardUpcomingItem(description=item[0], amount=item[1], due_date=item[2])
                    for item in repository.get_upcoming_payables()
                ],
                upcoming_receivables=[
                    DashboardUpcomingItem(description=item[0], amount=item[1], due_date=item[2])
                    for item in repository.get_upcoming_receivables()
                ],
                recent_transactions=[
                    DashboardRecentTransaction(
                        description=item[0],
                        context=item[1],
                        amount=item[2],
                        transaction_date=item[3],
                        account_name=item[4],
                        category_name=item[5],
                    )
                    for item in repository.get_recent_transactions()
                ],
            )
