from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation

from sqlalchemy.orm import sessionmaker

from app.core.exceptions import ValidationError
from app.models.finance import BankAccount, ContextType, ProfitDistribution, ProLabore, Transfer, TransferType
from app.repositories.bank_account_repository import BankAccountRepository
from app.repositories.transfer_repository import TransferRepository
from app.services.audit_service import AuditService


@dataclass(slots=True)
class TransferPayload:
    transfer_type: TransferType
    source_account_id: int
    target_account_id: int
    amount: str
    transfer_date: date
    description: str | None


@dataclass(slots=True)
class ProLaborePayload:
    company_account_id: int
    personal_account_id: int
    amount: str
    payment_date: date
    notes: str | None


@dataclass(slots=True)
class ProfitDistributionPayload:
    company_account_id: int
    personal_account_id: int
    amount: str
    distribution_date: date
    notes: str | None


class OwnerIntegrationService:
    def __init__(self, session_factory: sessionmaker, audit_service: AuditService) -> None:
        self.session_factory = session_factory
        self.audit_service = audit_service

    def list_transfers(self) -> list[Transfer]:
        with self.session_factory() as session:
            return TransferRepository(session).list_transfers()

    def create_transfer(self, payload: TransferPayload, user_id: int | None = None) -> Transfer:
        amount = self._parse_amount(payload.amount)
        with self.session_factory() as session:
            repository = TransferRepository(session)
            accounts = BankAccountRepository(session)
            source = accounts.get_by_id(payload.source_account_id)
            target = accounts.get_by_id(payload.target_account_id)
            self._validate_accounts(source, target)
            self._validate_transfer_type(payload.transfer_type, source, target)

            transfer = Transfer(
                transfer_type=payload.transfer_type,
                source_context=source.context,
                target_context=target.context,
                source_account_id=source.id,
                target_account_id=target.id,
                amount=amount,
                transfer_date=payload.transfer_date,
                description=self._clean_optional(payload.description),
                created_by_id=user_id,
            )
            repository.add_transfer(transfer)
            session.commit()
            session.refresh(transfer)
            self.audit_service.log(
                action="CRITICAL_TRANSFER",
                entity_name="Transfer",
                entity_id=str(transfer.id),
                user_id=user_id,
                details=f"Transferencia {transfer.transfer_type.value} registrada entre {source.context.value} e {target.context.value}",
            )
            return transfer

    def list_pro_labore(self) -> list[ProLabore]:
        with self.session_factory() as session:
            return TransferRepository(session).list_pro_labore()

    def create_pro_labore(self, payload: ProLaborePayload, user_id: int | None = None) -> ProLabore:
        amount = self._parse_amount(payload.amount)
        with self.session_factory() as session:
            repository = TransferRepository(session)
            accounts = BankAccountRepository(session)
            company_account = accounts.get_by_id(payload.company_account_id)
            personal_account = accounts.get_by_id(payload.personal_account_id)
            self._validate_company_to_personal(company_account, personal_account)

            entry = ProLabore(
                amount=amount,
                payment_date=payload.payment_date,
                company_account_id=company_account.id,
                personal_account_id=personal_account.id,
                notes=self._clean_optional(payload.notes),
                created_by_id=user_id,
            )
            repository.add_pro_labore(entry)
            session.commit()
            session.refresh(entry)
            self.audit_service.log(
                action="PRO_LABORE",
                entity_name="ProLabore",
                entity_id=str(entry.id),
                user_id=user_id,
                details="Pro-labore registrado com transferencia controlada entre empresa e pessoa fisica.",
            )
            return entry

    def list_profit_distributions(self) -> list[ProfitDistribution]:
        with self.session_factory() as session:
            return TransferRepository(session).list_profit_distributions()

    def create_profit_distribution(
        self,
        payload: ProfitDistributionPayload,
        user_id: int | None = None,
    ) -> ProfitDistribution:
        amount = self._parse_amount(payload.amount)
        with self.session_factory() as session:
            repository = TransferRepository(session)
            accounts = BankAccountRepository(session)
            company_account = accounts.get_by_id(payload.company_account_id)
            personal_account = accounts.get_by_id(payload.personal_account_id)
            self._validate_company_to_personal(company_account, personal_account)

            entry = ProfitDistribution(
                amount=amount,
                distribution_date=payload.distribution_date,
                company_account_id=company_account.id,
                personal_account_id=personal_account.id,
                notes=self._clean_optional(payload.notes),
                created_by_id=user_id,
            )
            repository.add_profit_distribution(entry)
            session.commit()
            session.refresh(entry)
            self.audit_service.log(
                action="PROFIT_DISTRIBUTION",
                entity_name="ProfitDistribution",
                entity_id=str(entry.id),
                user_id=user_id,
                details="Distribuicao de lucros registrada entre empresa e pessoa fisica.",
            )
            return entry

    def _validate_accounts(self, source: BankAccount | None, target: BankAccount | None) -> None:
        if source is None or target is None:
            raise ValidationError("Selecione contas de origem e destino validas.")
        if source.id == target.id:
            raise ValidationError("Origem e destino nao podem ser a mesma conta.")

    def _validate_transfer_type(self, transfer_type: TransferType, source: BankAccount, target: BankAccount) -> None:
        if transfer_type == TransferType.INTERNAL and source.context != target.context:
            raise ValidationError("Transferencia interna exige contas do mesmo contexto.")
        if transfer_type in {TransferType.OWNER_CONTRIBUTION}:
            if source.context != ContextType.PERSONAL or target.context != ContextType.COMPANY:
                raise ValidationError("Aporte exige origem PESSOAL e destino EMPRESA.")
        if transfer_type in {TransferType.OWNER_WITHDRAWAL}:
            if source.context != ContextType.COMPANY or target.context != ContextType.PERSONAL:
                raise ValidationError("Retirada exige origem EMPRESA e destino PESSOAL.")
        if transfer_type in {TransferType.PRO_LABORE, TransferType.PROFIT_DISTRIBUTION}:
            if source.context != ContextType.COMPANY or target.context != ContextType.PERSONAL:
                raise ValidationError("Esse tipo de transferencia exige origem EMPRESA e destino PESSOAL.")

    def _validate_company_to_personal(self, company_account: BankAccount | None, personal_account: BankAccount | None) -> None:
        if company_account is None or personal_account is None:
            raise ValidationError("Selecione contas validas para empresa e pessoa fisica.")
        if company_account.context != ContextType.COMPANY:
            raise ValidationError("A conta de origem deve ser empresarial.")
        if personal_account.context != ContextType.PERSONAL:
            raise ValidationError("A conta de destino deve ser pessoal.")

    def _parse_amount(self, raw_value: str) -> Decimal:
        normalized = raw_value.replace(".", "").replace(",", ".").strip()
        try:
            return Decimal(normalized or "0")
        except InvalidOperation as exc:
            raise ValidationError("Valor informado invalido.") from exc

    def _clean_optional(self, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None
