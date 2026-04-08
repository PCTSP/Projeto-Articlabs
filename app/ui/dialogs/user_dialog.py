from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QVBoxLayout

from app.models.user import Role
from app.services.settings_service import UserPayload


class UserDialog(QDialog):
    def __init__(self, roles: list[Role], parent=None) -> None:
        super().__init__(parent)
        self.roles = roles
        self.setWindowTitle("Novo Usuario")
        self.resize(420, 300)

        self.username_input = QLineEdit()
        self.password_input = QLineEdit()
        self.full_name_input = QLineEdit()
        self.email_input = QLineEdit()
        self.role_input = QComboBox()
        self.active_input = QCheckBox("Usuario ativo")
        self.active_input.setChecked(True)

        for role in roles:
            self.role_input.addItem(role.name, role.id)

        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow("Usuario", self.username_input)
        form.addRow("Senha", self.password_input)
        form.addRow("Nome completo", self.full_name_input)
        form.addRow("Email", self.email_input)
        form.addRow("Perfil", self.role_input)
        form.addRow("", self.active_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def payload(self) -> UserPayload:
        return UserPayload(
            username=self.username_input.text(),
            password=self.password_input.text(),
            full_name=self.full_name_input.text(),
            email=self.email_input.text(),
            role_id=self.role_input.currentData(),
            is_active=self.active_input.isChecked(),
        )
