from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class BrandLogo(QWidget):
    def __init__(self, width: int = 220, height: int = 156, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("brandLogoBox")
        self.setFixedSize(width, height)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        logo = QLabel()
        logo.setObjectName("brandLogo")
        logo.setAlignment(Qt.AlignCenter)
        logo_path = Path(__file__).resolve().parents[2] / "assets" / "artic_labs_logo.png"
        pixmap = QPixmap(str(logo_path))
        logo.setPixmap(pixmap.scaled(width, height, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        layout.addWidget(logo, 0, Qt.AlignCenter)
