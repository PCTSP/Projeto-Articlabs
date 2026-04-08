from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy.orm import sessionmaker

from app.core.exceptions import ValidationError
from app.models.finance import AccountsReceivable, BankAccount, Category, ContextType, EntryDirection
from app.repositories.bank_account_repository import BankAccountRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.receivables_repository import ReceivablesRepository
from app.services.audit_service import AuditService


@dataclass(slots=True)
class ReceivablePayload:
    context: ContextType
    description: str
    amount: str
    due_date: date
    status: str
    bank_account_id: int | None
    category_id: int | None


class ReceivablesService:
    def __init__(self, session_factory: sessionmaker, audit_service: AuditService) -> None:
        self.session_factory = session_factory
        self.audit_service = audit_service

    def list_receivables(self) -> list[AccountsReceivable]:
        with self.session_factory() as session:
            return ReceivablesRepository(session).list_active()

    def create_receivable(self, payload: ReceivablePayload, user_id: int | None = None) -> AccountsReceivable:
        amount = self._parse_amount(payload.amount)
        with self.session_factory() as session:
            account = BankAccountRepository(session).get_by_id(payload.bank_account_id) if payload.bank_account_id else None
            category = CategoryRepository(session).get_by_id(payload.category_id) if payload.category_id else None
            self._validate(payload, account, category)

            receivable = AccountsReceivable(
                context=payload.context,
                description=payload.description.strip(),
                amount=amount,
                due_date=payload.due_date,
                status=payload.status.strip() or "OPEN",
                bank_account_id=payload.bank_account_id,
                category_id=payload.category_id,
            )
            ReceivablesRepository(session).add(receivable)
            session.commit()
            session.refresh(receivable)
            self.audit_service.log(
                action="CREATE",
                entity_name="AccountsReceivable",
                entity_id=str(receivable.id),
                user_id=user_id,
                details=f"Conta a receber criada: {receivable.description}",
            )
            return receivable

    def update_receivable(self, receivable_id: int, payload: ReceivablePayload, user_id: int | None = None) -> AccountsReceivable:
        amount = self._parse_amount(payload.amount)
        with self.session_factory() as session:
            repository = ReceivablesRepository(session)
            receivable = repository.get_by_id(receivable_id)
            if not receivable or receivable.deleted_at is not None:
                raise ValidationError("Conta a receber nao encontrada.")

            account = BankAccountRepository(session).get_by_id(payload.bank_account_id) if payload.bank_account_id else None
            category = CategoryRepository(session).get_by_id(payload.category_id) if payload.category_id else None
            self._validate(payload, account, category)

            receivable.context = payload.context
            receivable.description = payload.description.strip()
            receivable.amount = amount
            receivable.due_date = payload.due_date
            receivable.status = payload.status.strip() or "OPEN"
            receivable.bank_account_id = payload.bank_account_id
            receivable.category_id = payload.category_id
            session.commit()
            self.audit_service.log(
                action="UPDATE",
                entity_name="AccountsReceivable",
                entity_id=str(receivable.id),
                user_id=user_id,
                details=f"Conta a receber atualizada: {receivable.description}",
            )
            return receivable

    def delete_receivable(self, receivable_id: int, user_id: int | None = None) -> None:
        with self.session_factory() as session:
            repository = ReceivablesRepository(session)
            receivable = repository.get_by_id(receivable_id)
            if not receivable or receivable.deleted_at is not None:
                raise ValidationError("Conta a receber nao encontrada.")
            receivable.deleted_at = datetime.utcnow()
            session.commit()
            self.audit_service.log(
                action="SOFT_DELETE",
                entity_name="AccountsReceivable",
                entity_id=str(receivable.id),
                user_id=user_id,
                details=f"Conta a receber excluida logicamente: {receivable.description}",
            )

    def _validate(self, payload: ReceivablePayload, account: BankAccount | None, category: Category | None) -> None:
        if not payload.description.strip():
            raise ValidationError("Informe a descricao da conta a receber.")
        if account and account.context != payload.context:
            raise ValidationError("A conta bancaria deve pertencer ao mesmo contexto.")
        if category and category.context != payload.context:
            raise ValidationError("A categoria deve pertencer ao mesmo contexto.")
        if category and category.direction != EntryDirection.INCOME:
            raise ValidationError("Conta a receber exige categoria de receita.")

    def _parse_amount(self, raw_value: str) -> Decimal:
        normalized = raw_value.replace(".", "").replace(",", ".").strip()
        try:
            return Decimal(normalized or "0")
        except InvalidOperation as exc:
            raise ValidationError("Valor da conta a receber invalido.") from exc
