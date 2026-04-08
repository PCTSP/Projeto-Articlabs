from __future__ import annotations

from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.widgets.dashboard_chart_card import DashboardChartCard
from app.ui.widgets.page_header import PageHeader
from app.ui.widgets.page_section import PageSection
from app.ui.widgets.stat_card import StatCard
from app.ui.widgets.summary_list_card import SummaryListCard
from app.utils.formatters import format_currency_brl


class DashboardView(QWidget):
    def __init__(self, app_context: AppContext, session_state: SessionState) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state = session_state
        self._build_ui()

    def _build_ui(self) -> None:
        snapshot = self.app_context.dashboard_service.get_snapshot()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        layout.addWidget(
            PageHeader(
                "Dashboard",
                "Visao consolidada inicial dos contextos empresarial e pessoal.",
            )
        )

        cards_grid = QGridLayout()
        cards_grid.setHorizontalSpacing(16)
        cards_grid.setVerticalSpacing(16)
        cards_grid.addWidget(StatCard("Saldo Empresa", format_currency_brl(snapshot.company_balance), "Contexto EMPRESA"), 0, 0)
        cards_grid.addWidget(StatCard("Saldo Pessoal", format_currency_brl(snapshot.personal_balance), "Contexto PESSOAL"), 0, 1)
        cards_grid.addWidget(StatCard("Saldo Consolidado", format_currency_brl(snapshot.consolidated_balance), "Visao integrada resumida"), 0, 2)
        cards_grid.addWidget(StatCard("Contas Ativas", str(snapshot.company_accounts + snapshot.personal_accounts), "Empresa + pessoal"), 0, 3)
        cards_grid.addWidget(StatCard("Receitas Empresa", format_currency_brl(snapshot.company_income), "Lancamentos de receita"), 1, 0)
        cards_grid.addWidget(StatCard("Despesas Empresa", format_currency_brl(snapshot.company_expense), "Lancamentos de despesa"), 1, 1)
        cards_grid.addWidget(StatCard("Receitas Pessoais", format_currency_brl(snapshot.personal_income), "Lancamentos pessoais"), 1, 2)
        cards_grid.addWidget(StatCard("Despesas Pessoais", format_currency_brl(snapshot.personal_expense), "Saidas pessoais"), 1, 3)
        layout.addLayout(cards_grid)

        upcoming_layout = QHBoxLayout()
        upcoming_layout.setSpacing(16)
        upcoming_layout.addWidget(
            SummaryListCard(
                "Contas a Pagar Proximas",
                [
                    f"{item.description} | {item.due_date.strftime('%d/%m')} | {format_currency_brl(item.amount)}"
                    for item in snapshot.upcoming_payables
                ],
                "Nenhuma conta a pagar aberta no momento.",
            )
        )
        upcoming_layout.addWidget(
            SummaryListCard(
                "Contas a Receber Proximas",
                [
                    f"{item.description} | {item.due_date.strftime('%d/%m')} | {format_currency_brl(item.amount)}"
                    for item in snapshot.upcoming_receivables
                ],
                "Nenhuma conta a receber aberta no momento.",
            )
        )
        layout.addLayout(upcoming_layout)

        layout.addWidget(
            DashboardChartCard(
                company_income=snapshot.company_income,
                company_expense=snapshot.company_expense,
                personal_income=snapshot.personal_income,
                personal_expense=snapshot.personal_expense,
            )
        )

        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(16)

        recent_section = PageSection("Movimentacoes Recentes")
        recent_section.setObjectName("recentTransactionsSection")
        if snapshot.recent_transactions:
            for item in snapshot.recent_transactions:
                line = QLabel(
                    f"{item.transaction_date.strftime('%d/%m/%Y')} | {item.context} | {item.description} | "
                    f"{item.account_name or '-'} | {item.category_name or '-'} | {format_currency_brl(item.amount)}"
                )
                line.setWordWrap(True)
                recent_section.body_layout.addWidget(line)
        else:
            empty = QLabel("Ainda nao ha movimentacoes registradas para exibir.")
            empty.setObjectName("mutedLabel")
            recent_section.body_layout.addWidget(empty)

        summary_section = PageSection("Leitura Gerencial")
        summary_section.setObjectName("managerialSection")
        summary_section.body_layout.addWidget(QLabel("Empresa e pessoal seguem totalmente separados no dominio operacional."))
        summary_section.body_layout.addWidget(QLabel("O consolidado aparece apenas como apoio visual, sem misturar registros."))
        summary_section.body_layout.addWidget(QLabel("Eventos criticos e integracoes entre contextos seguem reservados para modulos dedicados."))

        bottom_layout.addWidget(recent_section, 2)
        bottom_layout.addWidget(summary_section, 1)
        layout.addLayout(bottom_layout)
        layout.addStretch()
