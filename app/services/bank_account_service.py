from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy.orm import sessionmaker

from app.core.exceptions import ValidationError
from app.models.finance import BankAccount, ContextType
from app.repositories.bank_account_repository import BankAccountRepository
from app.services.audit_service import AuditService


@dataclass(slots=True)
class BankAccountPayload:
    context: ContextType
    name: str
    bank_name: str
    branch: str | None
    account_number: str | None
    account_type: str
    current_balance: str


class BankAccountService:
    def __init__(self, session_factory: sessionmaker, audit_service: AuditService) -> None:
        self.session_factory = session_factory
        self.audit_service = audit_service

    def list_accounts(self) -> list[BankAccount]:
        with self.session_factory() as session:
            repository = BankAccountRepository(session)
            return repository.list_active()

    def create_account(self, payload: BankAccountPayload, user_id: int | None = None) -> BankAccount:
        amount = self._parse_amount(payload.current_balance)
        with self.session_factory() as session:
            repository = BankAccountRepository(session)
            account = BankAccount(
                context=payload.context,
                name=payload.name.strip(),
                bank_name=payload.bank_name.strip(),
                branch=self._clean_optional(payload.branch),
                account_number=self._clean_optional(payload.account_number),
                account_type=payload.account_type.strip(),
                current_balance=amount,
            )
            self._validate(account)
            repository.add(account)
            session.commit()
            session.refresh(account)

            self.audit_service.log(
                action="CREATE",
                entity_name="BankAccount",
                entity_id=str(account.id),
                user_id=user_id,
                details=f"Conta criada: {account.name} ({account.context.value})",
            )
            return account

    def update_account(self, account_id: int, payload: BankAccountPayload, user_id: int | None = None) -> BankAccount:
        amount = self._parse_amount(payload.current_balance)
        with self.session_factory() as session:
            repository = BankAccountRepository(session)
            account = repository.get_by_id(account_id)
            if not account or account.deleted_at is not None:
                raise ValidationError("Conta bancaria nao encontrada.")

            account.context = payload.context
            account.name = payload.name.strip()
            account.bank_name = payload.bank_name.strip()
            account.branch = self._clean_optional(payload.branch)
            account.account_number = self._clean_optional(payload.account_number)
            account.account_type = payload.account_type.strip()
            account.current_balance = amount
            self._validate(account)
            session.commit()

            self.audit_service.log(
                action="UPDATE",
                entity_name="BankAccount",
                entity_id=str(account.id),
                user_id=user_id,
                details=f"Conta atualizada: {account.name}",
            )
            return account

    def delete_account(self, account_id: int, user_id: int | None = None) -> None:
        with self.session_factory() as session:
            repository = BankAccountRepository(session)
            account = repository.get_by_id(account_id)
            if not account or account.deleted_at is not None:
                raise ValidationError("Conta bancaria nao encontrada.")

            account.deleted_at = datetime.utcnow()
            account.is_active = False
            session.commit()
            self.audit_service.log(
                action="SOFT_DELETE",
                entity_name="BankAccount",
                entity_id=str(account.id),
                user_id=user_id,
                details=f"Conta excluida logicamente: {account.name}",
            )

    def _validate(self, account: BankAccount) -> None:
        if not account.name:
            raise ValidationError("Informe o nome da conta.")
        if not account.bank_name:
            raise ValidationError("Informe o banco da conta.")
        if not account.account_type:
            raise ValidationError("Informe o tipo da conta.")

    def _parse_amount(self, raw_value: str) -> Decimal:
        normalized = raw_value.replace(".", "").replace(",", ".").strip()
        try:
            return Decimal(normalized or "0")
        except InvalidOperation as exc:
            raise ValidationError("Saldo inicial invalido.") from exc

    def _clean_optional(self, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None
