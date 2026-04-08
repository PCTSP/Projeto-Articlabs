from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import sessionmaker

from app.core.config import AppConfig
from app.services.audit_service import AuditService
from app.services.auth_service import AuthService
from app.services.bank_account_service import BankAccountService
from app.services.category_service import CategoryService
from app.services.dashboard_service import DashboardService
from app.services.owner_integration_service import OwnerIntegrationService
from app.services.payables_service import PayablesService
from app.services.receivables_service import ReceivablesService
from app.services.report_service import ReportService
from app.services.settings_service import SettingsService
from app.services.transaction_service import TransactionService


@dataclass(slots=True)
class AppContext:
    config: AppConfig
    session_factory: sessionmaker
    auth_service: AuthService
    audit_service: AuditService
    dashboard_service: DashboardService
    bank_account_service: BankAccountService
    category_service: CategoryService
    owner_integration_service: OwnerIntegrationService
    payables_service: PayablesService
    receivables_service: ReceivablesService
    report_service: ReportService
    settings_service: SettingsService
    transaction_service: TransactionService
