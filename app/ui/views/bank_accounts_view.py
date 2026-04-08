from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QMessageBox, QPushButton, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.dialogs.bank_account_dialog import BankAccountDialog
from app.ui.widgets.data_table import DataTable
from app.ui.widgets.feedback import show_error, show_success
from app.ui.widgets.page_header import PageHeader
from app.utils.formatters import format_currency_brl


class BankAccountsView(QWidget):
    def __init__(self, app_context: AppContext, session_state: SessionState) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state = session_state
        self.table = DataTable(["Conta", "Contexto", "Banco", "Tipo", "Saldo"])
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)
        layout.addWidget(PageHeader("Contas Bancarias", "Gestao de contas empresariais e pessoais com separacao por contexto."))

        actions = QHBoxLayout()
        new_button = QPushButton("Nova Conta")
        edit_button = QPushButton("Editar")
        delete_button = QPushButton("Excluir")
        refresh_button = QPushButton("Atualizar")
        new_button.clicked.connect(self._create_account)
        edit_button.clicked.connect(self._edit_account)
        delete_button.clicked.connect(self._delete_account)
        refresh_button.clicked.connect(self.refresh)
        actions.addWidget(new_button)
        actions.addWidget(edit_button)
        actions.addWidget(delete_button)
        actions.addStretch()
        actions.addWidget(refresh_button)

        layout.addLayout(actions)
        layout.addWidget(self.table)
        self.table.doubleClicked.connect(lambda *_: self._edit_account())

    def refresh(self) -> None:
        accounts = self.app_context.bank_account_service.list_accounts()
        rows = [
            [
                account.name,
                "EMPRESA" if account.context.value == "COMPANY" else "PESSOAL",
                account.bank_name,
                account.account_type,
                format_currency_brl(account.current_balance),
            ]
            for account in accounts
        ]
        self.table.replace_rows(rows, [account.id for account in accounts])

    def _selected_account_id(self) -> int | None:
        return self.table.selected_row_id()

    def _create_account(self) -> None:
        dialog = BankAccountDialog(self)
        if dialog.exec():
            try:
                self.app_context.bank_account_service.create_account(dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Conta bancaria criada com sucesso.")

    def _edit_account(self) -> None:
        account_id = self._selected_account_id()
        if account_id is None:
            QMessageBox.information(self, "Selecao", "Selecione uma conta para editar.")
            return

        account = next((item for item in self.app_context.bank_account_service.list_accounts() if item.id == account_id), None)
        if account is None:
            QMessageBox.warning(self, "Conta", "Conta nao encontrada.")
            return

        dialog = BankAccountDialog(self, account)
        if dialog.exec():
            try:
                self.app_context.bank_account_service.update_account(account_id, dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Conta bancaria atualizada com sucesso.")

    def _delete_account(self) -> None:
        account_id = self._selected_account_id()
        if account_id is None:
            QMessageBox.information(self, "Selecao", "Selecione uma conta para excluir.")
            return

        confirmation = QMessageBox.question(self, "Excluir conta", "Deseja excluir logicamente a conta selecionada?")
        if confirmation != QMessageBox.Yes:
            return

        try:
            self.app_context.bank_account_service.delete_account(account_id, self.session_state.user_id)
        except Exception as exc:
            show_error(self, str(exc))
            return
        self.refresh()
        show_success(self, "Conta bancaria removida logicamente.")
