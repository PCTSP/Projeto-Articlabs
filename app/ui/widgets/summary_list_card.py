from __future__ import annotations

from collections.abc import Sequence

from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class SummaryListCard(QWidget):
    def __init__(self, title: str, items: Sequence[str], empty_text: str) -> None:
        super().__init__()
        self.setObjectName("pageSection")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        title_label = QLabel(title)
        title_label.setObjectName("sectionTitle")
        layout.addWidget(title_label)

        if items:
            for item in items:
                label = QLabel(item)
                label.setWordWrap(True)
                label.setObjectName("summaryLine")
                layout.addWidget(label)
        else:
            empty_label = QLabel(empty_text)
            empty_label.setObjectName("mutedLabel")
            empty_label.setWordWrap(True)
            layout.addWidget(empty_label)

        layout.addStretch()
