from __future__ import annotations

from decimal import Decimal
from math import pi

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from app.utils.formatters import format_currency_brl


class _ChartCanvas(QWidget):
    def __init__(self, series_values: dict[str, float], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._series_values = series_values
        self._mode = "Barras"
        self.setMinimumHeight(380)
        self.setMinimumWidth(680)

    def set_mode(self, mode: str) -> None:
        self._mode = mode
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor("#101318"))

        if self._mode == "Pizza":
            self._paint_pie_chart(painter)
        else:
            self._paint_bar_chart(painter)

    def _paint_bar_chart(self, painter: QPainter) -> None:
        rect = self.rect().adjusted(22, 20, -22, -20)
        title_font = QFont("Segoe UI", 10, QFont.Weight.DemiBold)
        painter.setFont(title_font)
        painter.setPen(QColor("#F0ECE6"))
        painter.drawText(rect.adjusted(0, 0, 0, -rect.height() + 24), Qt.AlignHCenter, "Receitas x Despesas por contexto")

        legend_y = rect.top() + 36
        self._draw_legend_item(painter, rect.center().x() - 80, legend_y, QColor("#F0B23C"), "Receitas")
        self._draw_legend_item(painter, rect.center().x() + 10, legend_y, QColor("#EA4B7A"), "Despesas")

        plot = rect.adjusted(28, 80, -28, -42)
        max_value = max(max(self._series_values.values()), 1.0)
        axis_pen = QPen(QColor("#2A2E36"))
        axis_pen.setWidth(1)
        painter.setPen(axis_pen)
        painter.drawLine(plot.bottomLeft(), plot.bottomRight())
        painter.drawLine(plot.bottomLeft(), plot.topLeft())

        income_values = [self._series_values["Receitas Empresa"], self._series_values["Receitas Pessoais"]]
        expense_values = [self._series_values["Despesas Empresa"], self._series_values["Despesas Pessoais"]]
        groups = ["Empresa", "Pessoal"]
        group_width = plot.width() / len(groups)
        bar_width = min(34.0, group_width * 0.22)

        for index, group in enumerate(groups):
            group_left = plot.left() + index * group_width
            center_x = group_left + group_width / 2

            income_height = 0 if max_value == 0 else (income_values[index] / max_value) * (plot.height() - 28)
            expense_height = 0 if max_value == 0 else (expense_values[index] / max_value) * (plot.height() - 28)

            income_rect = QRectF(center_x - bar_width - 6, plot.bottom() - income_height, bar_width, income_height)
            expense_rect = QRectF(center_x + 6, plot.bottom() - expense_height, bar_width, expense_height)

            painter.fillRect(income_rect, QColor("#F0B23C"))
            painter.fillRect(expense_rect, QColor("#EA4B7A"))

            painter.setPen(QColor("#B5AAA0"))
            painter.drawText(
                QRectF(group_left, plot.bottom() + 8, group_width, 24),
                Qt.AlignHCenter,
                group,
            )

        painter.setPen(QColor("#8F877E"))
        painter.drawText(QRectF(plot.left() - 6, plot.top() - 6, 56, 20), Qt.AlignLeft, format(max_value, ".0f"))

    def _paint_pie_chart(self, painter: QPainter) -> None:
        rect = self.rect().adjusted(22, 20, -22, -20)
        title_font = QFont("Segoe UI", 10, QFont.Weight.DemiBold)
        painter.setFont(title_font)
        painter.setPen(QColor("#F0ECE6"))
        painter.drawText(rect.adjusted(0, 0, 0, -rect.height() + 24), Qt.AlignHCenter, "Participação relativa das movimentações")

        chart_area = rect.adjusted(20, 54, -250, -34)
        diameter = min(chart_area.width(), chart_area.height())
        pie_rect = QRectF(
            chart_area.center().x() - diameter / 2,
            chart_area.center().y() - diameter / 2,
            diameter,
            diameter,
        )

        total = sum(value for value in self._series_values.values() if value > 0)
        colors = ["#F0B23C", "#D89F35", "#EA4B7A", "#7B8393"]
        start_angle = 90.0

        if total <= 0:
            painter.setBrush(QColor("#2A2E36"))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(pie_rect)
        else:
            for index, (label, value) in enumerate(self._series_values.items()):
                if value <= 0:
                    continue
                span_angle = (value / total) * 360.0
                painter.setBrush(QColor(colors[index]))
                painter.setPen(QPen(QColor("#101318"), 2))
                painter.drawPie(pie_rect, int(-start_angle * 16), int(-span_angle * 16))
                start_angle += span_angle

        legend_x = pie_rect.right() + 28
        legend_y = pie_rect.top() + 8
        for index, (label, value) in enumerate(self._series_values.items()):
            self._draw_legend_item(
                painter,
                legend_x,
                legend_y + index * 42,
                QColor(colors[index]),
                f"{label}  {format_currency_brl(Decimal(str(value)))}",
            )

    def _draw_legend_item(self, painter: QPainter, x: float, y: float, color: QColor, text: str) -> None:
        painter.setPen(Qt.NoPen)
        painter.setBrush(color)
        painter.drawRoundedRect(QRectF(x, y, 12, 12), 2, 2)
        painter.setPen(QColor("#D9D2C8"))
        painter.setFont(QFont("Segoe UI", 9))
        painter.drawText(QPointF(x + 18, y + 10), text)


class DashboardChartCard(QFrame):
    def __init__(
        self,
        company_income: Decimal,
        company_expense: Decimal,
        personal_income: Decimal,
        personal_expense: Decimal,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("dashboardChartCard")
        self.setMinimumHeight(500)
        self._series_values = {
            "Receitas Empresa": float(company_income),
            "Despesas Empresa": float(company_expense),
            "Receitas Pessoais": float(personal_income),
            "Despesas Pessoais": float(personal_expense),
        }
        self._chart_canvas = _ChartCanvas(self._series_values)
        self._total_label = QLabel()
        self._total_label.setObjectName("chartTotalLabel")
        self._mode_selector = QComboBox()
        self._build_ui()
        self._refresh_chart()

    def _build_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(22, 20, 22, 20)
        root_layout.setSpacing(18)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        title = QLabel("Leitura Visual do Fluxo")
        title.setObjectName("chartCardTitle")
        subtitle = QLabel("Compare receitas e despesas dos contextos empresa e pessoal.")
        subtitle.setObjectName("mutedLabel")
        subtitle.setWordWrap(True)
        text_layout.addWidget(title)
        text_layout.addWidget(subtitle)

        self._mode_selector.setObjectName("chartModeSelector")
        self._mode_selector.setFixedWidth(132)
        self._mode_selector.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self._mode_selector.addItems(["Barras", "Pizza"])
        self._mode_selector.currentTextChanged.connect(self._refresh_chart)

        header_layout.addLayout(text_layout, 1)
        header_layout.addWidget(self._mode_selector, 0, Qt.AlignTop)

        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(10)
        summary_label = QLabel("Volume monitorado:")
        summary_label.setObjectName("mutedLabel")
        summary_layout.addWidget(summary_label)
        summary_layout.addWidget(self._total_label)
        summary_layout.addStretch()

        root_layout.addLayout(header_layout)
        root_layout.addLayout(summary_layout)
        root_layout.addWidget(self._chart_canvas)

    def _refresh_chart(self) -> None:
        total = Decimal(str(sum(self._series_values.values())))
        self._total_label.setText(format_currency_brl(total))
        self._chart_canvas.set_mode(self._mode_selector.currentText())
