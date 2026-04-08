from __future__ import annotations

from sqlalchemy.orm import sessionmaker

from app.models.audit import AuditLog
from app.repositories.audit_repository import AuditRepository


class AuditService:
    def __init__(self, session_factory: sessionmaker) -> None:
        self.session_factory = session_factory

    def log(
        self,
        action: str,
        entity_name: str,
        details: str,
        user_id: int | None = None,
        entity_id: str | None = None,
    ) -> None:
        with self.session_factory() as session:
            repository = AuditRepository(session)
            repository.add(
                AuditLog(
                    user_id=user_id,
                    action=action,
                    entity_name=entity_name,
                    entity_id=entity_id,
                    details=details,
                )
            )
            session.commit()
