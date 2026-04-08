from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QVBoxLayout

from app.models.settings import AppSetting
from app.services.settings_service import SettingPayload


class SettingDialog(QDialog):
    def __init__(self, parent=None, setting: AppSetting | None = None) -> None:
        super().__init__(parent)
        self.setting = setting
        self.setWindowTitle("Configuracao")
        self.resize(420, 220)

        self.key_input = QLineEdit()
        self.value_input = QLineEdit()
        self.sensitive_input = QCheckBox("Configuracao sensivel")

        self._build_ui()
        if setting:
            self.key_input.setText(setting.key)
            self.key_input.setEnabled(False)
            self.value_input.setText(setting.value or "")
            self.sensitive_input.setChecked(setting.is_sensitive)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow("Chave", self.key_input)
        form.addRow("Valor", self.value_input)
        form.addRow("", self.sensitive_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def payload(self) -> SettingPayload:
        return SettingPayload(
            key=self.key_input.text(),
            value=self.value_input.text(),
            is_sensitive=self.sensitive_input.isChecked(),
        )
