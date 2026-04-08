from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import sessionmaker

from app.core.exceptions import ValidationError
from app.models.finance import Category, ContextType, EntryDirection
from app.repositories.category_repository import CategoryRepository
from app.services.audit_service import AuditService


@dataclass(slots=True)
class CategoryPayload:
    context: ContextType
    direction: EntryDirection
    name: str
    description: str | None
    color_tag: str | None


class CategoryService:
    def __init__(self, session_factory: sessionmaker, audit_service: AuditService) -> None:
        self.session_factory = session_factory
        self.audit_service = audit_service

    def list_categories(self) -> list[Category]:
        with self.session_factory() as session:
            repository = CategoryRepository(session)
            return repository.list_active()

    def create_category(self, payload: CategoryPayload, user_id: int | None = None) -> Category:
        with self.session_factory() as session:
            repository = CategoryRepository(session)
            category = Category(
                context=payload.context,
                direction=payload.direction,
                name=payload.name.strip(),
                description=self._clean_optional(payload.description),
                color_tag=self._clean_optional(payload.color_tag),
            )
            self._validate(category)
            repository.add(category)
            session.commit()
            session.refresh(category)

            self.audit_service.log(
                action="CREATE",
                entity_name="Category",
                entity_id=str(category.id),
                user_id=user_id,
                details=f"Categoria criada: {category.name} ({category.context.value})",
            )
            return category

    def update_category(self, category_id: int, payload: CategoryPayload, user_id: int | None = None) -> Category:
        with self.session_factory() as session:
            repository = CategoryRepository(session)
            category = repository.get_by_id(category_id)
            if not category or category.deleted_at is not None:
                raise ValidationError("Categoria nao encontrada.")

            category.context = payload.context
            category.direction = payload.direction
            category.name = payload.name.strip()
            category.description = self._clean_optional(payload.description)
            category.color_tag = self._clean_optional(payload.color_tag)
            self._validate(category)
            session.commit()

            self.audit_service.log(
                action="UPDATE",
                entity_name="Category",
                entity_id=str(category.id),
                user_id=user_id,
                details=f"Categoria atualizada: {category.name}",
            )
            return category

    def delete_category(self, category_id: int, user_id: int | None = None) -> None:
        with self.session_factory() as session:
            repository = CategoryRepository(session)
            category = repository.get_by_id(category_id)
            if not category or category.deleted_at is not None:
                raise ValidationError("Categoria nao encontrada.")

            category.deleted_at = datetime.utcnow()
            category.is_active = False
            session.commit()
            self.audit_service.log(
                action="SOFT_DELETE",
                entity_name="Category",
                entity_id=str(category.id),
                user_id=user_id,
                details=f"Categoria excluida logicamente: {category.name}",
            )

    def _validate(self, category: Category) -> None:
        if not category.name:
            raise ValidationError("Informe o nome da categoria.")

    def _clean_optional(self, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None
