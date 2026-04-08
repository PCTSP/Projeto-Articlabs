from __future__ import annotations

from PySide6.QtCore import QDate
from PySide6.QtWidgets import QComboBox, QDateEdit, QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QVBoxLayout

from app.models.finance import BankAccount, Transfer, TransferType
from app.services.owner_integration_service import TransferPayload


class TransferDialog(QDialog):
    def __init__(self, accounts: list[BankAccount], parent=None, transfer: Transfer | None = None) -> None:
        super().__init__(parent)
        self.accounts = accounts
        self.transfer = transfer
        self.setWindowTitle("Transferencia")
        self.resize(460, 320)

        self.type_input = QComboBox()
        self.type_input.addItem("Interna", TransferType.INTERNAL)
        self.type_input.addItem("Aporte", TransferType.OWNER_CONTRIBUTION)
        self.type_input.addItem("Retirada", TransferType.OWNER_WITHDRAWAL)
        self.type_input.addItem("Pro-labore", TransferType.PRO_LABORE)
        self.type_input.addItem("Distribuicao de Lucros", TransferType.PROFIT_DISTRIBUTION)

        self.source_account_input = QComboBox()
        self.target_account_input = QComboBox()
        for account in accounts:
            label = f"{account.name} | {account.context.value}"
            self.source_account_input.addItem(label, account.id)
            self.target_account_input.addItem(label, account.id)

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0,00")
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.description_input = QLineEdit()

        self._build_ui()
        if transfer:
            self._fill_form(transfer)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow("Tipo", self.type_input)
        form.addRow("Conta origem", self.source_account_input)
        form.addRow("Conta destino", self.target_account_input)
        form.addRow("Valor", self.amount_input)
        form.addRow("Data", self.date_input)
        form.addRow("Descricao", self.description_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _fill_form(self, transfer: Transfer) -> None:
        self.type_input.setCurrentIndex(self.type_input.findData(transfer.transfer_type))
        self.source_account_input.setCurrentIndex(self.source_account_input.findData(transfer.source_account_id))
        self.target_account_input.setCurrentIndex(self.target_account_input.findData(transfer.target_account_id))
        self.amount_input.setText(str(transfer.amount))
        self.date_input.setDate(QDate(transfer.transfer_date.year, transfer.transfer_date.month, transfer.transfer_date.day))
        self.description_input.setText(transfer.description or "")

    def payload(self) -> TransferPayload:
        return TransferPayload(
            transfer_type=self.type_input.currentData(),
            source_account_id=self.source_account_input.currentData(),
            target_account_id=self.target_account_input.currentData(),
            amount=self.amount_input.text(),
            transfer_date=self.date_input.date().toPython(),
            description=self.description_input.text(),
        )
