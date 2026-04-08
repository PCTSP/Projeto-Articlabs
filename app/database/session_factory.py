from __future__ import annotations

from sqlalchemy.orm import sessionmaker

from app.core.config import AppConfig
from app.database.engine import create_sqlite_engine


def create_session_factory(app_config: AppConfig) -> sessionmaker:
    engine = create_sqlite_engine(app_config)
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
