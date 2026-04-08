from __future__ import annotations

from PySide6.QtWidgets import QPushButton, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.widgets.data_table import DataTable
from app.ui.widgets.page_header import PageHeader


class AuditView(QWidget):
    def __init__(self, app_context: AppContext, session_state: SessionState) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state = session_state
        self.table = DataTable(["Data", "Acao", "Entidade", "ID", "Usuario", "Detalhes"])
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)
        layout.addWidget(PageHeader("Auditoria", "Historico de eventos criticos, autenticacao e alteracoes relevantes do sistema."))

        refresh_button = QPushButton("Atualizar")
        refresh_button.clicked.connect(self.refresh)
        layout.addWidget(refresh_button)
        layout.addWidget(self.table)

    def refresh(self) -> None:
        logs = self.app_context.report_service.get_audit_logs()
        rows = []
        ids = []
        for item in logs:
            rows.append(
                [
                    item.created_at.strftime("%d/%m/%Y %H:%M"),
                    item.action,
                    item.entity_name,
                    item.entity_id or "-",
                    str(item.user_id or "-"),
                    item.details or "-",
                ]
            )
            ids.append(item.id)
        self.table.replace_rows(rows, ids)
