from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from app.core.app_context import AppContext
from app.core.config import config
from app.database.bootstrap import bootstrap_database
from app.database.session_factory import create_session_factory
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
from app.ui.layouts.main_window import MainWindow
from app.ui.theme.theme_manager import apply_theme


def build_app_context() -> AppContext:
    bootstrap_database(config)
    session_factory = create_session_factory(config)
    audit_service = AuditService(session_factory)
    auth_service = AuthService(session_factory, audit_service)
    dashboard_service = DashboardService(session_factory)
    bank_account_service = BankAccountService(session_factory, audit_service)
    category_service = CategoryService(session_factory, audit_service)
    owner_integration_service = OwnerIntegrationService(session_factory, audit_service)
    payables_service = PayablesService(session_factory, audit_service)
    receivables_service = ReceivablesService(session_factory, audit_service)
    report_service = ReportService(session_factory)
    settings_service = SettingsService(session_factory, audit_service)
    transaction_service = TransactionService(session_factory, audit_service)
    return AppContext(
        config=config,
        session_factory=session_factory,
        auth_service=auth_service,
        audit_service=audit_service,
        dashboard_service=dashboard_service,
        bank_account_service=bank_account_service,
        category_service=category_service,
        owner_integration_service=owner_integration_service,
        payables_service=payables_service,
        receivables_service=receivables_service,
        report_service=report_service,
        settings_service=settings_service,
        transaction_service=transaction_service,
    )


def bootstrap_and_run() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(config.app_name)
    app.setOrganizationName(config.organization_name)
    apply_theme(app, config)

    context = build_app_context()
    window = MainWindow(context)
    window.show()
    return app.exec()
