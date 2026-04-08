from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QMessageBox, QPushButton, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.dialogs.payable_dialog import PayableDialog
from app.ui.widgets.data_table import DataTable
from app.ui.widgets.feedback import show_error, show_success
from app.ui.widgets.page_header import PageHeader
from app.utils.formatters import format_currency_brl


class AccountsPayableView(QWidget):
    def __init__(self, app_context: AppContext, session_state: SessionState) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state = session_state
        self.table = DataTable(["Descricao", "Contexto", "Conta", "Categoria", "Vencimento", "Status", "Valor"])
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)
        layout.addWidget(PageHeader("Contas a Pagar", "Compromissos futuros de despesa com rastreabilidade por contexto."))

        actions = QHBoxLayout()
        new_button = QPushButton("Nova Conta a Pagar")
        edit_button = QPushButton("Editar")
        delete_button = QPushButton("Excluir")
        refresh_button = QPushButton("Atualizar")
        new_button.clicked.connect(self._create_payable)
        edit_button.clicked.connect(self._edit_payable)
        delete_button.clicked.connect(self._delete_payable)
        refresh_button.clicked.connect(self.refresh)
        actions.addWidget(new_button)
        actions.addWidget(edit_button)
        actions.addWidget(delete_button)
        actions.addStretch()
        actions.addWidget(refresh_button)

        layout.addLayout(actions)
        layout.addWidget(self.table)
        self.table.doubleClicked.connect(lambda *_: self._edit_payable())

    def refresh(self) -> None:
        payables = self.app_context.payables_service.list_payables()
        accounts = {item.id: item for item in self.app_context.bank_account_service.list_accounts()}
        categories = {item.id: item for item in self.app_context.category_service.list_categories()}
        rows = []
        ids = []
        for item in payables:
            rows.append(
                [
                    item.description,
                    "EMPRESA" if item.context.value == "COMPANY" else "PESSOAL",
                    accounts[item.bank_account_id].name if item.bank_account_id in accounts else "-",
                    categories[item.category_id].name if item.category_id in categories else "-",
                    item.due_date.strftime("%d/%m/%Y"),
                    item.status,
                    format_currency_brl(item.amount),
                ]
            )
            ids.append(item.id)
        self.table.replace_rows(rows, ids)

    def _selected_id(self) -> int | None:
        return self.table.selected_row_id()

    def _dialog(self, payable=None) -> PayableDialog:
        return PayableDialog(
            self.app_context.bank_account_service.list_accounts(),
            self.app_context.category_service.list_categories(),
            self,
            payable,
        )

    def _create_payable(self) -> None:
        dialog = self._dialog()
        if dialog.exec():
            try:
                self.app_context.payables_service.create_payable(dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Conta a pagar criada com sucesso.")

    def _edit_payable(self) -> None:
        selected_id = self._selected_id()
        if selected_id is None:
            QMessageBox.information(self, "Selecao", "Selecione uma conta a pagar para editar.")
            return
        payable = next((item for item in self.app_context.payables_service.list_payables() if item.id == selected_id), None)
        if payable is None:
            QMessageBox.warning(self, "Conta a Pagar", "Registro nao encontrado.")
            return
        dialog = self._dialog(payable)
        if dialog.exec():
            try:
                self.app_context.payables_service.update_payable(selected_id, dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Conta a pagar atualizada com sucesso.")

    def _delete_payable(self) -> None:
        selected_id = self._selected_id()
        if selected_id is None:
            QMessageBox.information(self, "Selecao", "Selecione uma conta a pagar para excluir.")
            return
        if QMessageBox.question(self, "Excluir", "Deseja excluir logicamente a conta a pagar selecionada?") != QMessageBox.Yes:
            return
        try:
            self.app_context.payables_service.delete_payable(selected_id, self.session_state.user_id)
        except Exception as exc:
            show_error(self, str(exc))
            return
        self.refresh()
        show_success(self, "Conta a pagar removida logicamente.")
