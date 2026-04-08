from __future__ import annotations

from app.models.audit import AuditLog
from app.repositories.base_repository import BaseRepository


class AuditRepository(BaseRepository):
    def add(self, audit_log: AuditLog) -> None:
        self.session.add(audit_log)
