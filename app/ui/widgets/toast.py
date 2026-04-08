from __future__ import annotations

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QLabel, QWidget


class Toast(QLabel):
    def __init__(self, parent: QWidget, message: str, kind: str = "info") -> None:
        super().__init__(message, parent)
        self.setObjectName("toast")
        self.setProperty("kind", kind)
        self.setAlignment(Qt.AlignCenter)
        self.setWordWrap(True)
        self.setMinimumWidth(280)
        self.setMaximumWidth(420)
        self.setMargin(14)
        self.adjustSize()

    def show_for(self, duration_ms: int = 2200) -> None:
        parent = self.parentWidget()
        if parent is not None:
            x = max(16, parent.width() - self.width() - 24)
            y = 24
            self.move(x, y)
        self.show()
        self.raise_()
        QTimer.singleShot(duration_ms, self.close)
