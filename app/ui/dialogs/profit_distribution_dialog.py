from __future__ import annotations

from PySide6.QtCore import QDate
from PySide6.QtWidgets import QComboBox, QDateEdit, QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QVBoxLayout

from app.models.finance import BankAccount, ContextType, ProfitDistribution
from app.services.owner_integration_service import ProfitDistributionPayload


class ProfitDistributionDialog(QDialog):
    def __init__(self, accounts: list[BankAccount], parent=None, entry: ProfitDistribution | None = None) -> None:
        super().__init__(parent)
        self.accounts = accounts
        self.entry = entry
        self.setWindowTitle("Distribuicao de Lucros")
        self.resize(440, 300)

        self.company_account_input = QComboBox()
        self.personal_account_input = QComboBox()
        for account in accounts:
            if account.context == ContextType.COMPANY:
                self.company_account_input.addItem(account.name, account.id)
            if account.context == ContextType.PERSONAL:
                self.personal_account_input.addItem(account.name, account.id)

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0,00")
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.notes_input = QLineEdit()

        self._build_ui()
        if entry:
            self._fill_form(entry)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow("Conta empresa", self.company_account_input)
        form.addRow("Conta pessoal", self.personal_account_input)
        form.addRow("Valor", self.amount_input)
        form.addRow("Data", self.date_input)
        form.addRow("Observacoes", self.notes_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _fill_form(self, entry: ProfitDistribution) -> None:
        self.company_account_input.setCurrentIndex(self.company_account_input.findData(entry.company_account_id))
        self.personal_account_input.setCurrentIndex(self.personal_account_input.findData(entry.personal_account_id))
        self.amount_input.setText(str(entry.amount))
        self.date_input.setDate(QDate(entry.distribution_date.year, entry.distribution_date.month, entry.distribution_date.day))
        self.notes_input.setText(entry.notes or "")

    def payload(self) -> ProfitDistributionPayload:
        return ProfitDistributionPayload(
            company_account_id=self.company_account_input.currentData(),
            personal_account_id=self.personal_account_input.currentData(),
            amount=self.amount_input.text(),
            distribution_date=self.date_input.date().toPython(),
            notes=self.notes_input.text(),
        )
