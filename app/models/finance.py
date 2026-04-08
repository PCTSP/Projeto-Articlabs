from __future__ import annotations

from datetime import date
from decimal import Decimal
from enum import Enum

from sqlalchemy import Boolean, Date, Enum as SqlEnum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, SoftDeleteMixin, TimestampMixin
from app.utils.db_types import EncodedString


class ContextType(str, Enum):
    COMPANY = "COMPANY"
    PERSONAL = "PERSONAL"


class EntryDirection(str, Enum):
    INCOME = "INCOME"
    EXPENSE = "EXPENSE"


class TransactionStatus(str, Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    RECEIVED = "RECEIVED"
    CANCELLED = "CANCELLED"


class TransferType(str, Enum):
    INTERNAL = "INTERNAL"
    OWNER_CONTRIBUTION = "OWNER_CONTRIBUTION"
    OWNER_WITHDRAWAL = "OWNER_WITHDRAWAL"
    PRO_LABORE = "PRO_LABORE"
    PROFIT_DISTRIBUTION = "PROFIT_DISTRIBUTION"


class BankAccount(TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "bank_accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    context: Mapped[ContextType] = mapped_column(SqlEnum(ContextType), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    bank_name: Mapped[str] = mapped_column(EncodedString(120), nullable=False)
    branch: Mapped[str | None] = mapped_column(EncodedString(20))
    account_number: Mapped[str | None] = mapped_column(EncodedString(30))
    account_type: Mapped[str] = mapped_column(String(40), nullable=False)
    current_balance: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Category(TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    context: Mapped[ContextType] = mapped_column(SqlEnum(ContextType), nullable=False)
    direction: Mapped[EntryDirection] = mapped_column(SqlEnum(EntryDirection), nullable=False)
    name: Mapped[str] = mapped_column(EncodedString(120), nullable=False)
    description: Mapped[str | None] = mapped_column(EncodedString(255))
    color_tag: Mapped[str | None] = mapped_column(String(20))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Transaction(TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    context: Mapped[ContextType] = mapped_column(SqlEnum(ContextType), nullable=False)
    direction: Mapped[EntryDirection] = mapped_column(SqlEnum(EntryDirection), nullable=False)
    status: Mapped[TransactionStatus] = mapped_column(SqlEnum(TransactionStatus), default=TransactionStatus.PENDING, nullable=False)
    description: Mapped[str] = mapped_column(EncodedString(255), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    transaction_date: Mapped[date] = mapped_column(Date, nullable=False)
    due_date: Mapped[date | None] = mapped_column(Date)
    bank_account_id: Mapped[int | None] = mapped_column(ForeignKey("bank_accounts.id"))
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))


class AccountsPayable(TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "accounts_payable"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    context: Mapped[ContextType] = mapped_column(SqlEnum(ContextType), nullable=False)
    description: Mapped[str] = mapped_column(EncodedString(255), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="OPEN", nullable=False)
    bank_account_id: Mapped[int | None] = mapped_column(ForeignKey("bank_accounts.id"))
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))


class AccountsReceivable(TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "accounts_receivable"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    context: Mapped[ContextType] = mapped_column(SqlEnum(ContextType), nullable=False)
    description: Mapped[str] = mapped_column(EncodedString(255), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="OPEN", nullable=False)
    bank_account_id: Mapped[int | None] = mapped_column(ForeignKey("bank_accounts.id"))
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))


class Transfer(TimestampMixin, Base):
    __tablename__ = "transfers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    transfer_type: Mapped[TransferType] = mapped_column(SqlEnum(TransferType), nullable=False)
    source_context: Mapped[ContextType] = mapped_column(SqlEnum(ContextType), nullable=False)
    target_context: Mapped[ContextType] = mapped_column(SqlEnum(ContextType), nullable=False)
    source_account_id: Mapped[int] = mapped_column(ForeignKey("bank_accounts.id"), nullable=False)
    target_account_id: Mapped[int] = mapped_column(ForeignKey("bank_accounts.id"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    transfer_date: Mapped[date] = mapped_column(Date, nullable=False)
    description: Mapped[str | None] = mapped_column(EncodedString(255))
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))


class ProLabore(TimestampMixin, Base):
    __tablename__ = "pro_labore"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    payment_date: Mapped[date] = mapped_column(Date, nullable=False)
    company_account_id: Mapped[int] = mapped_column(ForeignKey("bank_accounts.id"), nullable=False)
    personal_account_id: Mapped[int] = mapped_column(ForeignKey("bank_accounts.id"), nullable=False)
    notes: Mapped[str | None] = mapped_column(EncodedString(255))
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))


class ProfitDistribution(TimestampMixin, Base):
    __tablename__ = "profit_distributions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    distribution_date: Mapped[date] = mapped_column(Date, nullable=False)
    company_account_id: Mapped[int] = mapped_column(ForeignKey("bank_accounts.id"), nullable=False)
    personal_account_id: Mapped[int] = mapped_column(ForeignKey("bank_accounts.id"), nullable=False)
    notes: Mapped[str | None] = mapped_column(EncodedString(255))
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))


class RecurringEntry(TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "recurring_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    context: Mapped[ContextType] = mapped_column(SqlEnum(ContextType), nullable=False)
    direction: Mapped[EntryDirection] = mapped_column(SqlEnum(EntryDirection), nullable=False)
    description: Mapped[str] = mapped_column(EncodedString(255), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    frequency: Mapped[str] = mapped_column(String(30), nullable=False)
    next_run_date: Mapped[date] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
