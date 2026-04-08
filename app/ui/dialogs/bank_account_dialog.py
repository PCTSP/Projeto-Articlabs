from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QVBoxLayout

from app.models.finance import BankAccount, ContextType
from app.services.bank_account_service import BankAccountPayload


class BankAccountDialog(QDialog):
    def __init__(self, parent=None, account: BankAccount | None = None) -> None:
        super().__init__(parent)
        self.account = account
        self.setWindowTitle("Conta Bancaria")
        self.resize(420, 280)

        self.context_input = QComboBox()
        self.context_input.addItem("Empresa", ContextType.COMPANY)
        self.context_input.addItem("Pessoal", ContextType.PERSONAL)

        self.name_input = QLineEdit()
        self.bank_name_input = QLineEdit()
        self.branch_input = QLineEdit()
        self.account_number_input = QLineEdit()
        self.account_type_input = QComboBox()
        self.account_type_input.addItems(["CORRENTE", "POUPANCA", "CAIXA", "INVESTIMENTO"])
        self.balance_input = QLineEdit()
        self.balance_input.setPlaceholderText("0,00")

        self._build_ui()
        if account:
            self._fill_form(account)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(12)
        form.addRow("Contexto", self.context_input)
        form.addRow("Nome da conta", self.name_input)
        form.addRow("Banco", self.bank_name_input)
        form.addRow("Agencia", self.branch_input)
        form.addRow("Numero", self.account_number_input)
        form.addRow("Tipo", self.account_type_input)
        form.addRow("Saldo atual", self.balance_input)
        layout.addLayout(form)

        actions = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        actions.accepted.connect(self.accept)
        actions.rejected.connect(self.reject)
        layout.addWidget(actions)

    def _fill_form(self, account: BankAccount) -> None:
        self.context_input.setCurrentIndex(self.context_input.findData(account.context))
        self.name_input.setText(account.name)
        self.bank_name_input.setText(account.bank_name)
        self.branch_input.setText(account.branch or "")
        self.account_number_input.setText(account.account_number or "")
        self.account_type_input.setCurrentText(account.account_type)
        self.balance_input.setText(str(account.current_balance))

    def payload(self) -> BankAccountPayload:
        return BankAccountPayload(
            context=self.context_input.currentData(),
            name=self.name_input.text(),
            bank_name=self.bank_name_input.text(),
            branch=self.branch_input.text(),
            account_number=self.account_number_input.text(),
            account_type=self.account_type_input.currentText(),
            current_balance=self.balance_input.text(),
        )
