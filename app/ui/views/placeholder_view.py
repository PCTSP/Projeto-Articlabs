from __future__ import annotations

from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from app.ui.widgets.page_header import PageHeader
from app.ui.widgets.page_section import PageSection


class PlaceholderView(QWidget):
    def __init__(self, title: str, description: str) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)
        layout.addWidget(PageHeader(title, description, "Estrutura visual pronta para evolucao do modulo."))

        section = PageSection("Em implementacao")
        section.body_layout.addWidget(QLabel(description))
        section.body_layout.addWidget(QLabel("A arquitetura desta tela ja esta encaixada na shell principal."))
        layout.addWidget(section)
        layout.addStretch()
