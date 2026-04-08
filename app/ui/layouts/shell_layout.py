from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QScrollArea, QStackedWidget, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.router import Router
from app.core.session import SessionState
from app.ui.views.accounts_payable_view import AccountsPayableView
from app.ui.views.accounts_receivable_view import AccountsReceivableView
from app.ui.views.audit_view import AuditView
from app.ui.views.bank_accounts_view import BankAccountsView
from app.ui.views.categories_view import CategoriesView
from app.ui.views.dashboard_view import DashboardView
from app.ui.views.placeholder_view import PlaceholderView
from app.ui.views.pro_labore_view import ProLaboreView
from app.ui.views.profit_distribution_view import ProfitDistributionView
from app.ui.views.reports_view import ReportsView
from app.ui.views.settings_view import SettingsView
from app.ui.views.transfers_view import TransfersView
from app.ui.views.transactions_view import TransactionsView
from app.ui.views.users_view import UsersView
from app.ui.widgets.sidebar import Sidebar


class ShellLayout(QWidget):
    def __init__(
        self,
        app_context: AppContext,
        session_state: SessionState,
        on_logout: Callable[[], None] | None = None,
    ) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state = session_state
        self.on_logout = on_logout
        self.router = Router()
        self.stacked_widget = QStackedWidget()
        self.sidebar = Sidebar(session_state)
        self._build_ui()
        self._register_routes()
        self.router.navigate("dashboard")

    def _build_ui(self) -> None:
        root_layout = QHBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(self.stacked_widget, 1)
        self.sidebar.route_selected.connect(self.router.navigate)
        if self.on_logout is not None:
            self.sidebar.logout_requested.connect(self.on_logout)

    def _add_route(self, route: str, page: QWidget) -> None:
        wrapped_page = self._wrap_page(page)
        self.stacked_widget.addWidget(wrapped_page)
        self.router.register(route, lambda route=route, page=wrapped_page: self._activate_route(route, page))

    def _wrap_page(self, page: QWidget) -> QScrollArea:
        container = QWidget()
        container.setObjectName("shellPageContainer")
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)
        container_layout.addWidget(page)
        container_layout.addStretch()

        scroll_area = QScrollArea()
        scroll_area.setObjectName("shellPageScrollArea")
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setWidget(container)
        return scroll_area

    def _activate_route(self, route: str, page: QWidget) -> None:
        self.stacked_widget.setCurrentWidget(page)
        self.sidebar.set_active_route(route)

    def _register_routes(self) -> None:
        self._add_route("dashboard", DashboardView(self.app_context, self.session_state))
        self._add_route("bank_accounts", BankAccountsView(self.app_context, self.session_state))
        self._add_route("categories", CategoriesView(self.app_context, self.session_state))
        self._add_route("transactions", TransactionsView(self.app_context, self.session_state))
        self._add_route("accounts_payable", AccountsPayableView(self.app_context, self.session_state))
        self._add_route("accounts_receivable", AccountsReceivableView(self.app_context, self.session_state))
        self._add_route("transfers", TransfersView(self.app_context, self.session_state))
        self._add_route("pro_labore", ProLaboreView(self.app_context, self.session_state))
        self._add_route("profit_distribution", ProfitDistributionView(self.app_context, self.session_state))
        self._add_route("reports", ReportsView(self.app_context, self.session_state))
        self._add_route("users", UsersView(self.app_context, self.session_state))
        self._add_route("audit", AuditView(self.app_context, self.session_state))
        self._add_route("settings", SettingsView(self.app_context, self.session_state))
