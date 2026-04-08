from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy.orm import sessionmaker

from app.core.exceptions import ValidationError
from app.models.finance import AccountsPayable, BankAccount, Category, ContextType, EntryDirection
from app.repositories.bank_account_repository import BankAccountRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.payables_repository import PayablesRepository
from app.services.audit_service import AuditService


@dataclass(slots=True)
class PayablePayload:
    context: ContextType
    description: str
    amount: str
    due_date: date
    status: str
    bank_account_id: int | None
    category_id: int | None


class PayablesService:
    def __init__(self, session_factory: sessionmaker, audit_service: AuditService) -> None:
        self.session_factory = session_factory
        self.audit_service = audit_service

    def list_payables(self) -> list[AccountsPayable]:
        with self.session_factory() as session:
            return PayablesRepository(session).list_active()

    def create_payable(self, payload: PayablePayload, user_id: int | None = None) -> AccountsPayable:
        amount = self._parse_amount(payload.amount)
        with self.session_factory() as session:
            account = BankAccountRepository(session).get_by_id(payload.bank_account_id) if payload.bank_account_id else None
            category = CategoryRepository(session).get_by_id(payload.category_id) if payload.category_id else None
            self._validate(payload, account, category)

            payable = AccountsPayable(
                context=payload.context,
                description=payload.description.strip(),
                amount=amount,
                due_date=payload.due_date,
                status=payload.status.strip() or "OPEN",
                bank_account_id=payload.bank_account_id,
                category_id=payload.category_id,
            )
            PayablesRepository(session).add(payable)
            session.commit()
            session.refresh(payable)
            self.audit_service.log(
                action="CREATE",
                entity_name="AccountsPayable",
                entity_id=str(payable.id),
                user_id=user_id,
                details=f"Conta a pagar criada: {payable.description}",
            )
            return payable

    def update_payable(self, payable_id: int, payload: PayablePayload, user_id: int | None = None) -> AccountsPayable:
        amount = self._parse_amount(payload.amount)
        with self.session_factory() as session:
            repository = PayablesRepository(session)
            payable = repository.get_by_id(payable_id)
            if not payable or payable.deleted_at is not None:
                raise ValidationError("Conta a pagar nao encontrada.")

            account = BankAccountRepository(session).get_by_id(payload.bank_account_id) if payload.bank_account_id else None
            category = CategoryRepository(session).get_by_id(payload.category_id) if payload.category_id else None
            self._validate(payload, account, category)

            payable.context = payload.context
            payable.description = payload.description.strip()
            payable.amount = amount
            payable.due_date = payload.due_date
            payable.status = payload.status.strip() or "OPEN"
            payable.bank_account_id = payload.bank_account_id
            payable.category_id = payload.category_id
            session.commit()
            self.audit_service.log(
                action="UPDATE",
                entity_name="AccountsPayable",
                entity_id=str(payable.id),
                user_id=user_id,
                details=f"Conta a pagar atualizada: {payable.description}",
            )
            return payable

    def delete_payable(self, payable_id: int, user_id: int | None = None) -> None:
        with self.session_factory() as session:
            repository = PayablesRepository(session)
            payable = repository.get_by_id(payable_id)
            if not payable or payable.deleted_at is not None:
                raise ValidationError("Conta a pagar nao encontrada.")
            payable.deleted_at = datetime.utcnow()
            session.commit()
            self.audit_service.log(
                action="SOFT_DELETE",
                entity_name="AccountsPayable",
                entity_id=str(payable.id),
                user_id=user_id,
                details=f"Conta a pagar excluida logicamente: {payable.description}",
            )

    def _validate(self, payload: PayablePayload, account: BankAccount | None, category: Category | None) -> None:
        if not payload.description.strip():
            raise ValidationError("Informe a descricao da conta a pagar.")
        if account and account.context != payload.context:
            raise ValidationError("A conta bancaria deve pertencer ao mesmo contexto.")
        if category and category.context != payload.context:
            raise ValidationError("A categoria deve pertencer ao mesmo contexto.")
        if category and category.direction != EntryDirection.EXPENSE:
            raise ValidationError("Conta a pagar exige categoria de despesa.")

    def _parse_amount(self, raw_value: str) -> Decimal:
        normalized = raw_value.replace(".", "").replace(",", ".").strip()
        try:
            return Decimal(normalized or "0")
        except InvalidOperation as exc:
            raise ValidationError("Valor da conta a pagar invalido.") from exc
