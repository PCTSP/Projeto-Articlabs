from __future__ import annotations

from PySide6.QtCore import QDate
from PySide6.QtWidgets import QComboBox, QDateEdit, QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QVBoxLayout

from app.models.finance import AccountsPayable, BankAccount, Category, ContextType, EntryDirection
from app.services.payables_service import PayablePayload


class PayableDialog(QDialog):
    def __init__(self, accounts: list[BankAccount], categories: list[Category], parent=None, payable: AccountsPayable | None = None) -> None:
        super().__init__(parent)
        self.accounts = accounts
        self.categories = categories
        self.payable = payable
        self.setWindowTitle("Conta a Pagar")
        self.resize(440, 320)

        self.context_input = QComboBox()
        self.context_input.addItem("Empresa", ContextType.COMPANY)
        self.context_input.addItem("Pessoal", ContextType.PERSONAL)
        self.description_input = QLineEdit()
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0,00")
        self.due_date_input = QDateEdit()
        self.due_date_input.setCalendarPopup(True)
        self.due_date_input.setDate(QDate.currentDate())
        self.status_input = QComboBox()
        self.status_input.addItems(["OPEN", "PAID", "OVERDUE", "CANCELLED"])
        self.bank_account_input = QComboBox()
        self.category_input = QComboBox()

        self._build_ui()
        self.context_input.currentIndexChanged.connect(self._reload_options)
        self._reload_options()
        if payable:
            self._fill_form(payable)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow("Contexto", self.context_input)
        form.addRow("Descricao", self.description_input)
        form.addRow("Valor", self.amount_input)
        form.addRow("Vencimento", self.due_date_input)
        form.addRow("Status", self.status_input)
        form.addRow("Conta bancaria", self.bank_account_input)
        form.addRow("Categoria", self.category_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _reload_options(self) -> None:
        context = self.context_input.currentData()
        self.bank_account_input.clear()
        self.bank_account_input.addItem("Nenhuma", None)
        for account in self.accounts:
            if account.context == context:
                self.bank_account_input.addItem(account.name, account.id)

        self.category_input.clear()
        self.category_input.addItem("Nenhuma", None)
        for category in self.categories:
            if category.context == context and category.direction == EntryDirection.EXPENSE:
                self.category_input.addItem(category.name, category.id)

    def _fill_form(self, payable: AccountsPayable) -> None:
        self.context_input.setCurrentIndex(self.context_input.findData(payable.context))
        self.description_input.setText(payable.description)
        self.amount_input.setText(str(payable.amount))
        self.due_date_input.setDate(QDate(payable.due_date.year, payable.due_date.month, payable.due_date.day))
        self.status_input.setCurrentText(payable.status)
        self._reload_options()
        self.bank_account_input.setCurrentIndex(self.bank_account_input.findData(payable.bank_account_id))
        self.category_input.setCurrentIndex(self.category_input.findData(payable.category_id))

    def payload(self) -> PayablePayload:
        return PayablePayload(
            context=self.context_input.currentData(),
            description=self.description_input.text(),
            amount=self.amount_input.text(),
            due_date=self.due_date_input.date().toPython(),
            status=self.status_input.currentText(),
            bank_account_id=self.bank_account_input.currentData(),
            category_id=self.category_input.currentData(),
        )
