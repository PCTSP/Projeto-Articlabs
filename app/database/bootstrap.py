from __future__ import annotations

from app.core.config import AppConfig
from app.database.base import Base
from app.database.engine import create_sqlite_engine
from app.database.seed import seed_initial_data
from app.models import audit, finance, profile, settings, user


def bootstrap_database(app_config: AppConfig) -> None:
    engine = create_sqlite_engine(app_config)
    Base.metadata.create_all(bind=engine)
    seed_initial_data(app_config)
