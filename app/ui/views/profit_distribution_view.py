from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QMessageBox, QPushButton, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.dialogs.profit_distribution_dialog import ProfitDistributionDialog
from app.ui.widgets.data_table import DataTable
from app.ui.widgets.feedback import show_error, show_success
from app.ui.widgets.page_header import PageHeader
from app.utils.formatters import format_currency_brl


class ProfitDistributionView(QWidget):
    def __init__(self, app_context: AppContext, session_state: SessionState) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state = session_state
        self.table = DataTable(["Conta Empresa", "Conta Pessoal", "Valor", "Data", "Observacoes"])
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)
        layout.addWidget(PageHeader("Distribuicao de Lucros", "Evento controlado de transferencia formal entre empresa e pessoa fisica."))

        actions = QHBoxLayout()
        new_button = QPushButton("Registrar Distribuicao")
        refresh_button = QPushButton("Atualizar")
        new_button.clicked.connect(self._create_entry)
        refresh_button.clicked.connect(self.refresh)
        actions.addWidget(new_button)
        actions.addStretch()
        actions.addWidget(refresh_button)
        layout.addLayout(actions)
        layout.addWidget(self.table)

    def refresh(self) -> None:
        entries = self.app_context.owner_integration_service.list_profit_distributions()
        accounts = {item.id: item for item in self.app_context.bank_account_service.list_accounts()}
        rows = []
        ids = []
        for item in entries:
            rows.append(
                [
                    accounts[item.company_account_id].name if item.company_account_id in accounts else "-",
                    accounts[item.personal_account_id].name if item.personal_account_id in accounts else "-",
                    format_currency_brl(item.amount),
                    item.distribution_date.strftime("%d/%m/%Y"),
                    item.notes or "-",
                ]
            )
            ids.append(item.id)
        self.table.replace_rows(rows, ids)

    def _create_entry(self) -> None:
        dialog = ProfitDistributionDialog(self.app_context.bank_account_service.list_accounts(), self)
        if dialog.exec():
            try:
                self.app_context.owner_integration_service.create_profit_distribution(dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Distribuicao de lucros registrada com sucesso.")
