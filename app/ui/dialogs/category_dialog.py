from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QTextEdit, QVBoxLayout

from app.models.finance import Category, ContextType, EntryDirection
from app.services.category_service import CategoryPayload


class CategoryDialog(QDialog):
    def __init__(self, parent=None, category: Category | None = None) -> None:
        super().__init__(parent)
        self.category = category
        self.setWindowTitle("Categoria")
        self.resize(420, 320)

        self.context_input = QComboBox()
        self.context_input.addItem("Empresa", ContextType.COMPANY)
        self.context_input.addItem("Pessoal", ContextType.PERSONAL)

        self.direction_input = QComboBox()
        self.direction_input.addItem("Receita", EntryDirection.INCOME)
        self.direction_input.addItem("Despesa", EntryDirection.EXPENSE)

        self.name_input = QLineEdit()
        self.description_input = QTextEdit()
        self.description_input.setFixedHeight(80)
        self.color_input = QLineEdit()
        self.color_input.setPlaceholderText("#173B63")

        self._build_ui()
        if category:
            self._fill_form(category)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(12)
        form.addRow("Contexto", self.context_input)
        form.addRow("Natureza", self.direction_input)
        form.addRow("Nome", self.name_input)
        form.addRow("Descricao", self.description_input)
        form.addRow("Cor", self.color_input)
        layout.addLayout(form)

        actions = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        actions.accepted.connect(self.accept)
        actions.rejected.connect(self.reject)
        layout.addWidget(actions)

    def _fill_form(self, category: Category) -> None:
        self.context_input.setCurrentIndex(self.context_input.findData(category.context))
        self.direction_input.setCurrentIndex(self.direction_input.findData(category.direction))
        self.name_input.setText(category.name)
        self.description_input.setPlainText(category.description or "")
        self.color_input.setText(category.color_tag or "")

    def payload(self) -> CategoryPayload:
        return CategoryPayload(
            context=self.context_input.currentData(),
            direction=self.direction_input.currentData(),
            name=self.name_input.text(),
            description=self.description_input.toPlainText(),
            color_tag=self.color_input.text(),
        )
