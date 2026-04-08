from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import sessionmaker

from app.core.exceptions import ValidationError
from app.models.settings import AppSetting
from app.models.user import User
from app.repositories.settings_repository import SettingsRepository
from app.services.audit_service import AuditService
from app.services.security_service import hash_password


@dataclass(slots=True)
class UserPayload:
    username: str
    password: str
    full_name: str
    email: str | None
    role_id: int
    is_active: bool


@dataclass(slots=True)
class SettingPayload:
    key: str
    value: str | None
    is_sensitive: bool


class SettingsService:
    def __init__(self, session_factory: sessionmaker, audit_service: AuditService) -> None:
        self.session_factory = session_factory
        self.audit_service = audit_service

    def list_users(self) -> list[User]:
        with self.session_factory() as session:
            return SettingsRepository(session).list_users()

    def list_roles(self):
        with self.session_factory() as session:
            return SettingsRepository(session).list_roles()

    def create_user(self, payload: UserPayload, user_id: int | None = None) -> User:
        with self.session_factory() as session:
            repository = SettingsRepository(session)
            if any(item.username.lower() == payload.username.strip().lower() for item in repository.list_users()):
                raise ValidationError("Ja existe um usuario com esse login.")
            if not payload.password.strip():
                raise ValidationError("Informe uma senha para o novo usuario.")

            user = User(
                username=payload.username.strip(),
                password_hash=hash_password(payload.password),
                full_name=payload.full_name.strip(),
                email=(payload.email or "").strip() or None,
                role_id=payload.role_id,
                is_active=payload.is_active,
            )
            if not user.username or not user.full_name:
                raise ValidationError("Usuario e nome completo sao obrigatorios.")
            repository.add_user(user)
            session.commit()
            session.refresh(user)
            self.audit_service.log(
                action="CREATE",
                entity_name="User",
                entity_id=str(user.id),
                user_id=user_id,
                details=f"Usuario criado: {user.username}",
            )
            return user

    def toggle_user_status(self, target_user_id: int, user_id: int | None = None) -> User:
        with self.session_factory() as session:
            repository = SettingsRepository(session)
            user = repository.get_user_by_id(target_user_id)
            if not user or user.deleted_at is not None:
                raise ValidationError("Usuario nao encontrado.")
            user.is_active = not user.is_active
            session.commit()
            self.audit_service.log(
                action="UPDATE",
                entity_name="User",
                entity_id=str(user.id),
                user_id=user_id,
                details=f"Usuario {'ativado' if user.is_active else 'desativado'}: {user.username}",
            )
            return user

    def list_settings(self) -> list[AppSetting]:
        with self.session_factory() as session:
            return SettingsRepository(session).list_settings()

    def save_setting(self, payload: SettingPayload, user_id: int | None = None) -> AppSetting:
        with self.session_factory() as session:
            repository = SettingsRepository(session)
            setting = repository.get_setting_by_key(payload.key.strip())
            if setting is None:
                setting = AppSetting(
                    key=payload.key.strip(),
                    value=payload.value,
                    is_sensitive=payload.is_sensitive,
                )
                repository.add_setting(setting)
            else:
                setting.value = payload.value
                setting.is_sensitive = payload.is_sensitive
            session.commit()
            session.refresh(setting)
            self.audit_service.log(
                action="UPDATE",
                entity_name="AppSetting",
                entity_id=str(setting.id),
                user_id=user_id,
                details=f"Configuracao salva: {setting.key}",
            )
            return setting
