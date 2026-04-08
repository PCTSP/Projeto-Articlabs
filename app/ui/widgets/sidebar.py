from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from app.core.session import SessionState
from app.ui.widgets.brand_logo import BrandLogo


class Sidebar(QWidget):
    route_selected = Signal(str)
    logout_requested = Signal()

    def __init__(self, session_state: SessionState) -> None:
        super().__init__()
        self.session_state = session_state
        self._buttons: dict[str, QPushButton] = {}
        self.setObjectName("sidebar")
        self.setFixedWidth(260)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 22, 18, 22)
        layout.setSpacing(8)

        logo = BrandLogo(108, 68)
        brand = QLabel("Sistema Financeiro")
        brand.setObjectName("sidebarBrand")
        brand.setWordWrap(True)
        subtitle = QLabel("Artic Labs")
        subtitle.setObjectName("sidebarSubtitle")
        subtitle.setWordWrap(True)
        profile = QLabel(f"{self.session_state.full_name}\n{self.session_state.role_name}")
        profile.setObjectName("sidebarProfile")
        profile.setAlignment(Qt.AlignCenter)

        layout.addSpacing(6)
        layout.addWidget(logo, 0, Qt.AlignHCenter)
        layout.addSpacing(12)
        layout.addWidget(brand)
        layout.addSpacing(2)
        layout.addWidget(subtitle)
        layout.addSpacing(18)
        layout.addWidget(profile)
        layout.addSpacing(16)

        items = [
            ("Dashboard", "dashboard"),
            ("Contas Bancárias", "bank_accounts"),
            ("Categorias", "categories"),
            ("Lançamentos", "transactions"),
            ("Contas a Pagar", "accounts_payable"),
            ("Contas a Receber", "accounts_receivable"),
            ("Transferências", "transfers"),
            ("Pro-labore", "pro_labore"),
            ("Distribuição de Lucros", "profit_distribution"),
            ("Relatórios", "reports"),
            ("Usuários", "users"),
            ("Auditoria", "audit"),
            ("Configurações", "settings"),
        ]

        for label, route in items:
            button = QPushButton(label)
            button.setProperty("navButton", True)
            button.clicked.connect(lambda _checked=False, route=route: self.route_selected.emit(route))
            layout.addWidget(button)
            self._buttons[route] = button

        layout.addStretch()

        logout_button = QPushButton("Sair")
        logout_button.setObjectName("logoutButton")
        logout_button.clicked.connect(self.logout_requested.emit)
        layout.addWidget(logout_button)

    def set_active_route(self, route_name: str) -> None:
        for route, button in self._buttons.items():
            button.setProperty("active", route == route_name)
            button.style().unpolish(button)
            button.style().polish(button)
            button.update()
