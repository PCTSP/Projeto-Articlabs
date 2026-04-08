from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QVBoxLayout,
)

from app.models.finance import (
    BankAccount,
    Category,
    ContextType,
    EntryDirection,
    Transaction,
    TransactionStatus,
)
from app.services.transaction_service import TransactionPayload


class TransactionDialog(QDialog):
    def __init__(
        self,
        accounts: list[BankAccount],
        categories: list[Category],
        parent=None,
        transaction: Transaction | None = None,
    ) -> None:
        super().__init__(parent)
        self.accounts = accounts
        self.categories = categories
        self.transaction = transaction

        self.setWindowTitle("Lancamento")
        self.resize(460, 360)

        self.context_input = QComboBox()
        self.context_input.addItem("Empresa", ContextType.COMPANY)
        self.context_input.addItem("Pessoal", ContextType.PERSONAL)

        self.direction_input = QComboBox()
        self.direction_input.addItem("Receita", EntryDirection.INCOME)
        self.direction_input.addItem("Despesa", EntryDirection.EXPENSE)

        self.status_input = QComboBox()
        self.status_input.addItem("Pendente", TransactionStatus.PENDING)
        self.status_input.addItem("Pago", TransactionStatus.PAID)
        self.status_input.addItem("Recebido", TransactionStatus.RECEIVED)
        self.status_input.addItem("Cancelado", TransactionStatus.CANCELLED)

        self.description_input = QLineEdit()
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0,00")
        self.transaction_date_input = QDateEdit()
        self.transaction_date_input.setCalendarPopup(True)
        self.transaction_date_input.setDate(QDate.currentDate())
        self.due_date_input = QDateEdit()
        self.due_date_input.setCalendarPopup(True)
        self.due_date_input.setDate(QDate.currentDate())
        self.bank_account_input = QComboBox()
        self.category_input = QComboBox()

        self._build_ui()
        self.context_input.currentIndexChanged.connect(self._reload_account_options)
        self.context_input.currentIndexChanged.connect(self._reload_category_options)
        self.direction_input.currentIndexChanged.connect(self._reload_category_options)
        self._reload_account_options()
        self._reload_category_options()

        if transaction:
            self._fill_form(transaction)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(12)
        form.addRow("Contexto", self.context_input)
        form.addRow("Natureza", self.direction_input)
        form.addRow("Status", self.status_input)
        form.addRow("Descricao", self.description_input)
        form.addRow("Valor", self.amount_input)
        form.addRow("Data do lancamento", self.transaction_date_input)
        form.addRow("Vencimento", self.due_date_input)
        form.addRow("Conta bancaria", self.bank_account_input)
        form.addRow("Categoria", self.category_input)
        layout.addLayout(form)

        actions = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        actions.accepted.connect(self.accept)
        actions.rejected.connect(self.reject)
        layout.addWidget(actions)

    def _reload_account_options(self) -> None:
        selected_context = self.context_input.currentData()
        self.bank_account_input.clear()
        self.bank_account_input.addItem("Nenhuma", None)
        for account in self.accounts:
            if account.context == selected_context:
                self.bank_account_input.addItem(account.name, account.id)

    def _reload_category_options(self) -> None:
        selected_context = self.context_input.currentData()
        selected_direction = self.direction_input.currentData()
        self.category_input.clear()
        self.category_input.addItem("Nenhuma", None)
        for category in self.categories:
            if category.context == selected_context and category.direction == selected_direction:
                self.category_input.addItem(category.name, category.id)

    def _fill_form(self, transaction: Transaction) -> None:
        self.context_input.setCurrentIndex(self.context_input.findData(transaction.context))
        self.direction_input.setCurrentIndex(self.direction_input.findData(transaction.direction))
        self.status_input.setCurrentIndex(self.status_input.findData(transaction.status))
        self.description_input.setText(transaction.description)
        self.amount_input.setText(str(transaction.amount))
        self.transaction_date_input.setDate(QDate(transaction.transaction_date.year, transaction.transaction_date.month, transaction.transaction_date.day))
        due = transaction.due_date or transaction.transaction_date
        self.due_date_input.setDate(QDate(due.year, due.month, due.day))
        self._reload_account_options()
        self._reload_category_options()
        self.bank_account_input.setCurrentIndex(self.bank_account_input.findData(transaction.bank_account_id))
        self.category_input.setCurrentIndex(self.category_input.findData(transaction.category_id))

    def payload(self) -> TransactionPayload:
        due_date = self.due_date_input.date().toPython()
        return TransactionPayload(
            context=self.context_input.currentData(),
            direction=self.direction_input.currentData(),
            status=self.status_input.currentData(),
            description=self.description_input.text(),
            amount=self.amount_input.text(),
            transaction_date=self.transaction_date_input.date().toPython(),
            due_date=due_date,
            bank_account_id=self.bank_account_input.currentData(),
            category_id=self.category_input.currentData(),
        )
