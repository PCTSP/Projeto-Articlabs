from __future__ import annotations

from datetime import datetime

from sqlalchemy.orm import sessionmaker

from app.core.exceptions import AuthenticationError
from app.core.session import SessionState
from app.repositories.user_repository import UserRepository
from app.services.audit_service import AuditService
from app.services.security_service import verify_password


class AuthService:
    def __init__(self, session_factory: sessionmaker, audit_service: AuditService) -> None:
        self.session_factory = session_factory
        self.audit_service = audit_service

    def authenticate(self, username: str, password: str) -> SessionState:
        with self.session_factory() as session:
            repository = UserRepository(session)
            user = repository.get_by_username(username.strip())

            if not user or not verify_password(password, user.password_hash):
                self.audit_service.log(
                    action="LOGIN_FAILED",
                    entity_name="User",
                    details=f"Tentativa de login invalida para o usuario {username}",
                )
                raise AuthenticationError("Usuario ou senha invalidos.")

            if not user.is_active:
                raise AuthenticationError("Usuario inativo. Procure um administrador.")

            user.last_login_at = datetime.utcnow()
            session.commit()

            self.audit_service.log(
                action="LOGIN_SUCCESS",
                entity_name="User",
                entity_id=str(user.id),
                user_id=user.id,
                details=f"Login realizado por {user.username}",
            )

            return SessionState(
                user_id=user.id,
                username=user.username,
                full_name=user.full_name,
                role_name=user.role.name,
            )
