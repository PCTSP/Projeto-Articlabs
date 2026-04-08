from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QAbstractItemView, QHeaderView, QTableWidget, QTableWidgetItem


class DataTable(QTableWidget):
    def __init__(self, columns: list[str]) -> None:
        super().__init__(0, len(columns))
        self.columns = columns
        self.setHorizontalHeaderLabels(columns)
        self._configure()

    def _configure(self) -> None:
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setAlternatingRowColors(True)
        self.verticalHeader().setVisible(False)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.setShowGrid(False)

    def replace_rows(self, rows: list[list[str]], row_ids: list[int]) -> None:
        self.setRowCount(len(rows))
        for row_index, row_values in enumerate(rows):
            for column_index, value in enumerate(row_values):
                item = QTableWidgetItem(value)
                if column_index == len(row_values) - 1:
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.setItem(row_index, column_index, item)
            self.item(row_index, 0).setData(Qt.UserRole, row_ids[row_index])

    def selected_row_id(self) -> int | None:
        current_row = self.currentRow()
        if current_row < 0:
            return None
        item = self.item(current_row, 0)
        if item is None:
            return None
        return item.data(Qt.UserRole)
