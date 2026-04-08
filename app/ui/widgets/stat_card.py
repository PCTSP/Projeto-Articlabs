from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QSizePolicy, QVBoxLayout, QWidget


class StatCard(QWidget):
    def __init__(self, title: str, value: str, caption: str) -> None:
        super().__init__()
        self.setObjectName("statCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(8)
        self.setMinimumHeight(138)

        title_label = QLabel(title)
        title_label.setObjectName("statCardTitle")
        value_label = QLabel(value)
        value_label.setObjectName("statCardValue")
        value_label.setMinimumHeight(42)
        value_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        value_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        caption_label = QLabel(caption)
        caption_label.setObjectName("statCardCaption")
        caption_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addWidget(caption_label)
