from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from app.models.finance import ContextType
from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.widgets.page_header import PageHeader
from app.ui.widgets.page_section import PageSection
from app.ui.widgets.stat_card import StatCard
from app.ui.widgets.summary_list_card import SummaryListCard
from app.utils.formatters import format_currency_brl


class ReportsView(QWidget):
    def __init__(self, app_context: AppContext, session_state: SessionState) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state = session_state
        self.context_filter = QComboBox()
        self.context_filter.addItem("Todos os contextos", None)
        self.context_filter.addItem("Empresa", ContextType.COMPANY)
        self.context_filter.addItem("Pessoal", ContextType.PERSONAL)
        self.content_layout = QVBoxLayout()
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)
        root.addWidget(PageHeader("Relatorios", "Leitura consolidada do fluxo financeiro, categorias e compromissos em aberto."))

        filter_row = QHBoxLayout()
        refresh_button = QPushButton("Atualizar")
        refresh_button.clicked.connect(self.refresh)
        self.context_filter.currentIndexChanged.connect(self.refresh)
        filter_row.addWidget(QLabel("Contexto"))
        filter_row.addWidget(self.context_filter)
        filter_row.addStretch()
        filter_row.addWidget(refresh_button)
        root.addLayout(filter_row)
        root.addLayout(self.content_layout)

    def refresh(self) -> None:
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        snapshot = self.app_context.report_service.build_snapshot(context=self.context_filter.currentData())

        cards = QGridLayout()
        cards.setHorizontalSpacing(16)
        cards.setVerticalSpacing(16)
        cards.addWidget(StatCard("Receitas", format_currency_brl(snapshot.income_total), "Periodo atual filtrado"), 0, 0)
        cards.addWidget(StatCard("Despesas", format_currency_brl(snapshot.expense_total), "Periodo atual filtrado"), 0, 1)
        cards.addWidget(StatCard("Saldo Liquido", format_currency_brl(snapshot.balance), "Receitas menos despesas"), 0, 2)
        cards.addWidget(StatCard("Transacoes", str(len(snapshot.transactions)), "Lancamentos considerados"), 0, 3)
        self.content_layout.addLayout(cards)

        lists = QHBoxLayout()
        lists.setSpacing(16)
        lists.addWidget(
            SummaryListCard(
                "Despesas por Categoria",
                [f"{name} | {format_currency_brl(total)}" for name, total in snapshot.expenses_by_category],
                "Sem despesas registradas para o filtro atual.",
            )
        )
        lists.addWidget(
            SummaryListCard(
                "Receitas por Categoria",
                [f"{name} | {format_currency_brl(total)}" for name, total in snapshot.incomes_by_category],
                "Sem receitas registradas para o filtro atual.",
            )
        )
        self.content_layout.addLayout(lists)

        open_items = PageSection("Compromissos em Aberto")
        if snapshot.open_payables:
            open_items.body_layout.addWidget(QLabel("Contas a pagar:"))
            for item in snapshot.open_payables[:5]:
                open_items.body_layout.addWidget(
                    QLabel(f"{item.description} | {item.due_date.strftime('%d/%m/%Y')} | {format_currency_brl(item.amount)}")
                )
        else:
            open_items.body_layout.addWidget(QLabel("Nenhuma conta a pagar em aberto."))

        if snapshot.open_receivables:
            open_items.body_layout.addWidget(QLabel("Contas a receber:"))
            for item in snapshot.open_receivables[:5]:
                open_items.body_layout.addWidget(
                    QLabel(f"{item.description} | {item.due_date.strftime('%d/%m/%Y')} | {format_currency_brl(item.amount)}")
                )
        else:
            open_items.body_layout.addWidget(QLabel("Nenhuma conta a receber em aberto."))
        self.content_layout.addWidget(open_items)
