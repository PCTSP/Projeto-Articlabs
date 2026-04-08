from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from app.core.config import AppConfig


def create_sqlite_engine(app_config: AppConfig) -> Engine:
    app_config.data_dir.mkdir(parents=True, exist_ok=True)
    return create_engine(f"sqlite:///{app_config.database_path}", echo=False, future=True)
