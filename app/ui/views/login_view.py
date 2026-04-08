from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.widgets.brand_logo import BrandLogo


class LoginView(QWidget):
    def __init__(self, app_context: AppContext, on_login_success: Callable[[SessionState], None]) -> None:
        super().__init__()
        self.app_context = app_context
        self.on_login_success = on_login_success
        self.username_input = QLineEdit()
        self.password_input = QLineEdit()
        self.feedback_label = QLabel("")
        self.login_button = QPushButton("Entrar")
        self._build_ui()

    def _build_ui(self) -> None:
        self.setObjectName("loginPage")
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(72, 36, 72, 48)
        root_layout.setSpacing(18)

        top_logo = BrandLogo(260, 180)
        root_layout.addWidget(top_logo, 0, Qt.AlignHCenter)

        container = QHBoxLayout()
        container.setSpacing(48)

        left_panel = QVBoxLayout()
        left_panel.setSpacing(12)
        left_panel.setAlignment(Qt.AlignCenter)
        eyebrow = QLabel("PLATAFORMA INTERNA ARTIC LABS")
        eyebrow.setObjectName("brandEyebrow")
        branding = QLabel("Sistema Financeiro")
        branding.setObjectName("brandTitle")
        subtitle = QLabel("Artic Labs")
        subtitle.setObjectName("brandSubtitle")
        for widget in (eyebrow, branding, subtitle):
            widget.setAlignment(Qt.AlignHCenter)
            widget.setMaximumWidth(760)
            widget.setWordWrap(True)
        left_panel.addStretch()
        left_panel.addWidget(eyebrow)
        left_panel.addWidget(branding)
        left_panel.addSpacing(6)
        left_panel.addWidget(subtitle)
        left_panel.addStretch()

        form_card = QFrame()
        form_card.setObjectName("loginCard")
        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(32, 32, 32, 32)
        form_layout.setSpacing(16)

        card_tag = QLabel("ACESSO RESTRITO")
        card_tag.setObjectName("loginTag")

        title = QLabel("Acesso ao sistema")
        title.setObjectName("loginTitle")
        description = QLabel("Entre com suas credenciais locais para acessar o ambiente financeiro da operacao.")
        description.setWordWrap(True)
        description.setObjectName("mutedLabel")

        self.username_input.setPlaceholderText("Usuario")
        self.password_input.setPlaceholderText("Senha")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.feedback_label.setObjectName("errorLabel")
        self.feedback_label.setWordWrap(True)

        self.login_button.clicked.connect(self._attempt_login)
        self.password_input.returnPressed.connect(self._attempt_login)

        form_layout.addWidget(card_tag)
        form_layout.addWidget(title)
        form_layout.addWidget(description)
        form_layout.addSpacing(10)
        form_layout.addWidget(self.username_input)
        form_layout.addWidget(self.password_input)
        form_layout.addWidget(self.feedback_label)
        form_layout.addSpacing(8)
        form_layout.addWidget(self.login_button)
        footer_note = QLabel("Ambiente interno para uso operacional da equipe.")
        footer_note.setObjectName("loginFooter")
        footer_note.setWordWrap(True)
        form_layout.addWidget(footer_note)

        right_panel = QVBoxLayout()
        right_panel.addStretch()
        right_panel.addWidget(form_card)
        right_panel.addStretch()

        container.addLayout(left_panel, 3)
        container.addLayout(right_panel, 2)
        root_layout.addLayout(container, 1)

    def _attempt_login(self) -> None:
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            self.feedback_label.setText("Informe usuario e senha para continuar.")
            return

        try:
            session_state = self.app_context.auth_service.authenticate(username, password)
        except Exception as exc:
            self.feedback_label.setText(str(exc))
            return

        self.feedback_label.setText("")
        self.on_login_success(session_state)
