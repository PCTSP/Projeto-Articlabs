from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QMessageBox, QPushButton, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.dialogs.user_dialog import UserDialog
from app.ui.widgets.data_table import DataTable
from app.ui.widgets.feedback import show_error, show_success
from app.ui.widgets.page_header import PageHeader


class UsersView(QWidget):
    def __init__(self, app_context: AppContext, session_state: SessionState) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state = session_state
        self.table = DataTable(["Usuario", "Nome", "Email", "Perfil", "Status"])
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)
        layout.addWidget(PageHeader("Usuarios", "Gestao local de acessos e perfis para operacao do sistema."))

        actions = QHBoxLayout()
        new_button = QPushButton("Novo Usuario")
        toggle_button = QPushButton("Ativar / Desativar")
        refresh_button = QPushButton("Atualizar")
        new_button.clicked.connect(self._create_user)
        toggle_button.clicked.connect(self._toggle_user)
        refresh_button.clicked.connect(self.refresh)
        actions.addWidget(new_button)
        actions.addWidget(toggle_button)
        actions.addStretch()
        actions.addWidget(refresh_button)
        layout.addLayout(actions)
        layout.addWidget(self.table)

    def refresh(self) -> None:
        users = self.app_context.settings_service.list_users()
        rows = []
        ids = []
        for user in users:
            rows.append(
                [
                    user.username,
                    user.full_name,
                    user.email or "-",
                    user.role.name,
                    "ATIVO" if user.is_active else "INATIVO",
                ]
            )
            ids.append(user.id)
        self.table.replace_rows(rows, ids)

    def _create_user(self) -> None:
        dialog = UserDialog(self.app_context.settings_service.list_roles(), self)
        if dialog.exec():
            try:
                self.app_context.settings_service.create_user(dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Usuario criado com sucesso.")

    def _toggle_user(self) -> None:
        selected_id = self.table.selected_row_id()
        if selected_id is None:
            QMessageBox.information(self, "Selecao", "Selecione um usuario para alterar o status.")
            return
        try:
            self.app_context.settings_service.toggle_user_status(selected_id, self.session_state.user_id)
        except Exception as exc:
            show_error(self, str(exc))
            return
        self.refresh()
        show_success(self, "Status do usuario atualizado.")
