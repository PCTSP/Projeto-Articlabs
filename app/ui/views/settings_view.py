from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QMessageBox, QPushButton, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.dialogs.setting_dialog import SettingDialog
from app.ui.widgets.data_table import DataTable
from app.ui.widgets.feedback import show_error, show_success
from app.ui.widgets.page_header import PageHeader


class SettingsView(QWidget):
    def __init__(self, app_context: AppContext, session_state: SessionState) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state = session_state
        self.table = DataTable(["Chave", "Valor", "Sensivel"])
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)
        layout.addWidget(PageHeader("Configuracoes", "Parametros locais da aplicacao com persistencia em SQLite."))

        actions = QHBoxLayout()
        new_button = QPushButton("Nova Configuracao")
        edit_button = QPushButton("Editar")
        refresh_button = QPushButton("Atualizar")
        new_button.clicked.connect(self._create_setting)
        edit_button.clicked.connect(self._edit_setting)
        refresh_button.clicked.connect(self.refresh)
        actions.addWidget(new_button)
        actions.addWidget(edit_button)
        actions.addStretch()
        actions.addWidget(refresh_button)
        layout.addLayout(actions)
        layout.addWidget(self.table)

    def refresh(self) -> None:
        settings = self.app_context.settings_service.list_settings()
        rows = []
        ids = []
        for setting in settings:
            rows.append([setting.key, setting.value or "-", "SIM" if setting.is_sensitive else "NAO"])
            ids.append(setting.id)
        self.table.replace_rows(rows, ids)

    def _create_setting(self) -> None:
        dialog = SettingDialog(self)
        if dialog.exec():
            try:
                self.app_context.settings_service.save_setting(dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Configuracao salva com sucesso.")

    def _edit_setting(self) -> None:
        selected_id = self.table.selected_row_id()
        if selected_id is None:
            QMessageBox.information(self, "Selecao", "Selecione uma configuracao para editar.")
            return
        setting = next((item for item in self.app_context.settings_service.list_settings() if item.id == selected_id), None)
        if setting is None:
            QMessageBox.warning(self, "Configuracoes", "Configuracao nao encontrada.")
            return
        dialog = SettingDialog(self, setting)
        if dialog.exec():
            try:
                self.app_context.settings_service.save_setting(dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Configuracao atualizada com sucesso.")
