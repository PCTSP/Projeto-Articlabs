from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QMessageBox, QPushButton, QVBoxLayout, QWidget

from app.core.app_context import AppContext
from app.core.session import SessionState
from app.ui.dialogs.category_dialog import CategoryDialog
from app.ui.widgets.data_table import DataTable
from app.ui.widgets.feedback import show_error, show_success
from app.ui.widgets.page_header import PageHeader


class CategoriesView(QWidget):
    def __init__(self, app_context: AppContext, session_state: SessionState) -> None:
        super().__init__()
        self.app_context = app_context
        self.session_state = session_state
        self.table = DataTable(["Nome", "Contexto", "Natureza", "Cor"])
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)
        layout.addWidget(PageHeader("Categorias", "Classificacao financeira por contexto, natureza e uso operacional."))

        actions = QHBoxLayout()
        new_button = QPushButton("Nova Categoria")
        edit_button = QPushButton("Editar")
        delete_button = QPushButton("Excluir")
        refresh_button = QPushButton("Atualizar")
        new_button.clicked.connect(self._create_category)
        edit_button.clicked.connect(self._edit_category)
        delete_button.clicked.connect(self._delete_category)
        refresh_button.clicked.connect(self.refresh)
        actions.addWidget(new_button)
        actions.addWidget(edit_button)
        actions.addWidget(delete_button)
        actions.addStretch()
        actions.addWidget(refresh_button)

        layout.addLayout(actions)
        layout.addWidget(self.table)
        self.table.doubleClicked.connect(lambda *_: self._edit_category())

    def refresh(self) -> None:
        categories = self.app_context.category_service.list_categories()
        rows = [
            [
                category.name,
                "EMPRESA" if category.context.value == "COMPANY" else "PESSOAL",
                "RECEITA" if category.direction.value == "INCOME" else "DESPESA",
                category.color_tag or "-",
            ]
            for category in categories
        ]
        self.table.replace_rows(rows, [category.id for category in categories])

    def _selected_category_id(self) -> int | None:
        return self.table.selected_row_id()

    def _create_category(self) -> None:
        dialog = CategoryDialog(self)
        if dialog.exec():
            try:
                self.app_context.category_service.create_category(dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Categoria criada com sucesso.")

    def _edit_category(self) -> None:
        category_id = self._selected_category_id()
        if category_id is None:
            QMessageBox.information(self, "Selecao", "Selecione uma categoria para editar.")
            return

        category = next((item for item in self.app_context.category_service.list_categories() if item.id == category_id), None)
        if category is None:
            QMessageBox.warning(self, "Categoria", "Categoria nao encontrada.")
            return

        dialog = CategoryDialog(self, category)
        if dialog.exec():
            try:
                self.app_context.category_service.update_category(category_id, dialog.payload(), self.session_state.user_id)
            except Exception as exc:
                show_error(self, str(exc))
                return
            self.refresh()
            show_success(self, "Categoria atualizada com sucesso.")

    def _delete_category(self) -> None:
        category_id = self._selected_category_id()
        if category_id is None:
            QMessageBox.information(self, "Selecao", "Selecione uma categoria para excluir.")
            return

        confirmation = QMessageBox.question(self, "Excluir categoria", "Deseja excluir logicamente a categoria selecionada?")
        if confirmation != QMessageBox.Yes:
            return

        try:
            self.app_context.category_service.delete_category(category_id, self.session_state.user_id)
        except Exception as exc:
            show_error(self, str(exc))
            return
        self.refresh()
        show_success(self, "Categoria removida logicamente.")
