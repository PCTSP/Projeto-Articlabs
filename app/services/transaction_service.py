from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy.orm import sessionmaker

from app.core.exceptions import ValidationError
from app.models.finance import (
    BankAccount,
    Category,
    ContextType,
    EntryDirection,
    Transaction,
    TransactionStatus,
)
from app.repositories.bank_account_repository import BankAccountRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.transaction_repository import TransactionRepository
from app.services.audit_service import AuditService


@dataclass(slots=True)
class TransactionPayload:
    context: ContextType
    direction: EntryDirection
    status: TransactionStatus
    description: str
    amount: str
    transaction_date: date
    due_date: date | None
    bank_account_id: int | None
    category_id: int | None


class TransactionService:
    def __init__(self, session_factory: sessionmaker, audit_service: AuditService) -> None:
        self.session_factory = session_factory
        self.audit_service = audit_service

    def list_transactions(self) -> list[Transaction]:
        with self.session_factory() as session:
            repository = TransactionRepository(session)
            transactions = repository.list_active()
            for item in transactions:
                if item.bank_account_id:
                    _ = item.bank_account_id
                if item.category_id:
                    _ = item.category_id
            return transactions

    def create_transaction(self, payload: TransactionPayload, user_id: int | None = None) -> Transaction:
        amount = self._parse_amount(payload.amount)
        with self.session_factory() as session:
            repository = TransactionRepository(session)
            account_repo = BankAccountRepository(session)
            category_repo = CategoryRepository(session)

            account = account_repo.get_by_id(payload.bank_account_id) if payload.bank_account_id else None
            category = category_repo.get_by_id(payload.category_id) if payload.category_id else None
            self._validate_payload(payload, account, category)

            transaction = Transaction(
                context=payload.context,
                direction=payload.direction,
                status=payload.status,
                description=payload.description.strip(),
                amount=amount,
                transaction_date=payload.transaction_date,
                due_date=payload.due_date,
                bank_account_id=payload.bank_account_id,
                category_id=payload.category_id,
                created_by_id=user_id,
            )
            repository.add(transaction)
            session.commit()
            session.refresh(transaction)

            self.audit_service.log(
                action="CREATE",
                entity_name="Transaction",
                entity_id=str(transaction.id),
                user_id=user_id,
                details=f"Lancamento criado: {transaction.description}",
            )
            return transaction

    def update_transaction(self, transaction_id: int, payload: TransactionPayload, user_id: int | None = None) -> Transaction:
        amount = self._parse_amount(payload.amount)
        with self.session_factory() as session:
            repository = TransactionRepository(session)
            account_repo = BankAccountRepository(session)
            category_repo = CategoryRepository(session)
            transaction = repository.get_by_id(transaction_id)
            if not transaction or transaction.deleted_at is not None:
                raise ValidationError("Lancamento nao encontrado.")

            account = account_repo.get_by_id(payload.bank_account_id) if payload.bank_account_id else None
            category = category_repo.get_by_id(payload.category_id) if payload.category_id else None
            self._validate_payload(payload, account, category)

            transaction.context = payload.context
            transaction.direction = payload.direction
            transaction.status = payload.status
            transaction.description = payload.description.strip()
            transaction.amount = amount
            transaction.transaction_date = payload.transaction_date
            transaction.due_date = payload.due_date
            transaction.bank_account_id = payload.bank_account_id
            transaction.category_id = payload.category_id
            session.commit()

            self.audit_service.log(
                action="UPDATE",
                entity_name="Transaction",
                entity_id=str(transaction.id),
                user_id=user_id,
                details=f"Lancamento atualizado: {transaction.description}",
            )
            return transaction

    def delete_transaction(self, transaction_id: int, user_id: int | None = None) -> None:
        with self.session_factory() as session:
            repository = TransactionRepository(session)
            transaction = repository.get_by_id(transaction_id)
            if not transaction or transaction.deleted_at is not None:
                raise ValidationError("Lancamento nao encontrado.")

            transaction.deleted_at = datetime.utcnow()
            session.commit()
            self.audit_service.log(
                action="SOFT_DELETE",
                entity_name="Transaction",
                entity_id=str(transaction.id),
                user_id=user_id,
                details=f"Lancamento excluido logicamente: {transaction.description}",
            )

    def _validate_payload(
        self,
        payload: TransactionPayload,
        account: BankAccount | None,
        category: Category | None,
    ) -> None:
        if not payload.description.strip():
            raise ValidationError("Informe a descricao do lancamento.")
        if account and account.context != payload.context:
            raise ValidationError("A conta bancaria deve pertencer ao mesmo contexto do lancamento.")
        if category and category.context != payload.context:
            raise ValidationError("A categoria deve pertencer ao mesmo contexto do lancamento.")
        if category and category.direction != payload.direction:
            raise ValidationError("A categoria deve ter a mesma natureza do lancamento.")

    def _parse_amount(self, raw_value: str) -> Decimal:
        normalized = raw_value.replace(".", "").replace(",", ".").strip()
        try:
            return Decimal(normalized or "0")
        except InvalidOperation as exc:
            raise ValidationError("Valor do lancamento invalido.") from exc
