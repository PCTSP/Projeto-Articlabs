from __future__ import annotations

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from app.core.config import AppConfig


def apply_theme(app: QApplication, app_config: AppConfig) -> None:
    app.setFont(QFont("Segoe UI", 10))
    if app_config.theme_path.exists():
        app.setStyleSheet(app_config.theme_path.read_text(encoding="utf-8"))
