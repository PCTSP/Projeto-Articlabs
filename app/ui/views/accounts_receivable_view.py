from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QMessageBox, QPushButton, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.dialogs.receivable_dialog import ReceivableDialog
from app.ui.widgets.data_table import DataTable
from app.ui.widgets.feedback import show_error, show_success
from app.ui.widgets.page_header import PageHeader
from app.utils.formatters import format_currency_brl


class AccountsReceivableView(QWidget):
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
        layout.addWidget(PageHeader("Contas a Receber", "Previsao de entradas futuras com controle por contexto e categoria."))

        actions = QHBoxLayout()
        new_button = QPushButton("Nova Conta a Receber")
        edit_button = QPushButton("Editar")
        delete_button = QPushButton("Excluir")
        refresh_button = QPushButton("Atualizar")
        new_button.clicked.connect(self._create_receivable)
        edit_button.clicked.connect(self._edit_receivable)
        delete_button.clicked.connect(self._delete_receivable)
        refresh_button.clicked.connect(self.refresh)
        actions.addWidget(new_button)
        actions.addWidget(edit_button)
        actions.addWidget(delete_button)
        actions.addStretch()
        actions.addWidget(refresh_button)

        layout.addLayout(actions)
        layout.addWidget(self.table)
        self.table.doubleClicked.connect(lambda *_: self._edit_receivable())

    def refresh(self) -> None:
        receivables = self.app_context.receivables_service.list_receivables()
        accounts = {item.id: item for item in self.app_context.bank_account_service.list_accounts()}
        categories = {item.id: item for item in self.app_context.category_service.list_categories()}
        rows = []
        ids = []
        for item in receivables:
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

    def _dialog(self, receivable=None) -> ReceivableDialog:
        return ReceivableDialog(
            self.app_context.bank_account_service.list_accounts(),
            self.app_context.category_service.list_categories(),
            self,
            receivable,
        )

    def _create_receivable(self) -> None:
        dialog = self._dialog()
        if dialog.exec():
            try:
                self.app_context.receivables_service.create_receivable(dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Conta a receber criada com sucesso.")

    def _edit_receivable(self) -> None:
        selected_id = self._selected_id()
        if selected_id is None:
            QMessageBox.information(self, "Selecao", "Selecione uma conta a receber para editar.")
            return
        receivable = next((item for item in self.app_context.receivables_service.list_receivables() if item.id == selected_id), None)
        if receivable is None:
            QMessageBox.warning(self, "Conta a Receber", "Registro nao encontrado.")
            return
        dialog = self._dialog(receivable)
        if dialog.exec():
            try:
                self.app_context.receivables_service.update_receivable(selected_id, dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Conta a receber atualizada com sucesso.")

    def _delete_receivable(self) -> None:
        selected_id = self._selected_id()
        if selected_id is None:
            QMessageBox.information(self, "Selecao", "Selecione uma conta a receber para excluir.")
            return
        if QMessageBox.question(self, "Excluir", "Deseja excluir logicamente a conta a receber selecionada?") != QMessageBox.Yes:
            return
        try:
            self.app_context.receivables_service.delete_receivable(selected_id, self.session_state.user_id)
        except Exception as exc:
            show_error(self, str(exc))
            return
        self.refresh()
        show_success(self, "Conta a receber removida logicamente.")
