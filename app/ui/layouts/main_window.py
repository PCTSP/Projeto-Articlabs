from __future__ import annotations

from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QMainWindow

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.layouts.shell_layout import ShellLayout
from app.ui.views.login_view import LoginView


class MainWindow(QMainWindow):
    def __init__(self, app_context: AppContext) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state: SessionState | None = None
        self._is_centered = False

        self.setWindowTitle("Sistema Financeiro")
        self.resize(1480, 920)
        self.setMinimumSize(1200, 760)
        self._show_login()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        if not self._is_centered:
            self._center_on_screen()
            self._is_centered = True

    def _show_login(self) -> None:
        self.session_state = None
        self.setCentralWidget(LoginView(self.app_context, self._handle_login_success))

    def _handle_login_success(self, session_state: SessionState) -> None:
        self.session_state = session_state
        self.setCentralWidget(ShellLayout(self.app_context, session_state, self._handle_logout))
        self.statusBar().showMessage(f"Sessao iniciada: {session_state.full_name}", 5000)

    def _handle_logout(self) -> None:
        self.statusBar().showMessage("Sessao encerrada.", 3000)
        self._show_login()

    def _center_on_screen(self) -> None:
        screen = self.screen() or QGuiApplication.primaryScreen()
        if screen is None:
            return
        geometry = self.frameGeometry()
        geometry.moveCenter(screen.availableGeometry().center())
        self.move(geometry.topLeft())
