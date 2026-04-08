from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QMessageBox, QPushButton, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.dialogs.transaction_dialog import TransactionDialog
from app.ui.widgets.data_table import DataTable
from app.ui.widgets.feedback import show_error, show_success
from app.ui.widgets.page_header import PageHeader
from app.utils.formatters import format_currency_brl


class TransactionsView(QWidget):
    def __init__(self, app_context: AppContext, session_state: SessionState) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state = session_state
        self.table = DataTable(["Descricao", "Contexto", "Natureza", "Status", "Conta", "Categoria", "Valor", "Data"])
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)
        layout.addWidget(PageHeader("Lancamentos", "Registro de receitas e despesas com contexto, conta e categoria consistentes."))

        actions = QHBoxLayout()
        new_button = QPushButton("Novo Lancamento")
        edit_button = QPushButton("Editar")
        delete_button = QPushButton("Excluir")
        refresh_button = QPushButton("Atualizar")
        new_button.clicked.connect(self._create_transaction)
        edit_button.clicked.connect(self._edit_transaction)
        delete_button.clicked.connect(self._delete_transaction)
        refresh_button.clicked.connect(self.refresh)
        actions.addWidget(new_button)
        actions.addWidget(edit_button)
        actions.addWidget(delete_button)
        actions.addStretch()
        actions.addWidget(refresh_button)

        layout.addLayout(actions)
        layout.addWidget(self.table)
        self.table.doubleClicked.connect(lambda *_: self._edit_transaction())

    def refresh(self) -> None:
        transactions = self.app_context.transaction_service.list_transactions()
        accounts = {item.id: item for item in self.app_context.bank_account_service.list_accounts()}
        categories = {item.id: item for item in self.app_context.category_service.list_categories()}

        rows = []
        ids = []
        for transaction in transactions:
            account_name = accounts[transaction.bank_account_id].name if transaction.bank_account_id in accounts else "-"
            category_name = categories[transaction.category_id].name if transaction.category_id in categories else "-"
            rows.append(
                [
                    transaction.description,
                    "EMPRESA" if transaction.context.value == "COMPANY" else "PESSOAL",
                    "RECEITA" if transaction.direction.value == "INCOME" else "DESPESA",
                    transaction.status.value,
                    account_name,
                    category_name,
                    format_currency_brl(transaction.amount),
                    transaction.transaction_date.strftime("%d/%m/%Y"),
                ]
            )
            ids.append(transaction.id)
        self.table.replace_rows(rows, ids)

    def _selected_transaction_id(self) -> int | None:
        return self.table.selected_row_id()

    def _open_dialog(self, transaction=None) -> TransactionDialog:
        accounts = self.app_context.bank_account_service.list_accounts()
        categories = self.app_context.category_service.list_categories()
        return TransactionDialog(accounts, categories, self, transaction)

    def _create_transaction(self) -> None:
        dialog = self._open_dialog()
        if dialog.exec():
            try:
                self.app_context.transaction_service.create_transaction(dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Lancamento criado com sucesso.")

    def _edit_transaction(self) -> None:
        transaction_id = self._selected_transaction_id()
        if transaction_id is None:
            QMessageBox.information(self, "Selecao", "Selecione um lancamento para editar.")
            return

        transaction = next((item for item in self.app_context.transaction_service.list_transactions() if item.id == transaction_id), None)
        if transaction is None:
            QMessageBox.warning(self, "Lancamento", "Lancamento nao encontrado.")
            return

        dialog = self._open_dialog(transaction)
        if dialog.exec():
            try:
                self.app_context.transaction_service.update_transaction(transaction_id, dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Lancamento atualizado com sucesso.")

    def _delete_transaction(self) -> None:
        transaction_id = self._selected_transaction_id()
        if transaction_id is None:
            QMessageBox.information(self, "Selecao", "Selecione um lancamento para excluir.")
            return

        confirmation = QMessageBox.question(self, "Excluir lancamento", "Deseja excluir logicamente o lancamento selecionado?")
        if confirmation != QMessageBox.Yes:
            return

        try:
            self.app_context.transaction_service.delete_transaction(transaction_id, self.session_state.user_id)
        except Exception as exc:
            show_error(self, str(exc))
            return
        self.refresh()
        show_success(self, "Lancamento removido logicamente.")
