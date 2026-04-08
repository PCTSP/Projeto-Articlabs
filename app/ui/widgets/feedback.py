from __future__ import annotations

from PySide6.QtWidgets import QWidget

from app.ui.widgets.toast import Toast


def show_success(parent: QWidget, message: str) -> None:
    Toast(parent, message, "success").show_for()


def show_error(parent: QWidget, message: str) -> None:
    Toast(parent, message, "error").show_for(3200)
