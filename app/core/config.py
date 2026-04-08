from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class AppConfig:
    app_name: str = "Sistema Financeiro"
    organization_name: str = "Sistema Financeiro"
    database_filename: str = "projeto_ian.db"
    theme_filename: str = "styles.qss"

    @property
    def project_root(self) -> Path:
        return Path(__file__).resolve().parents[2]

    @property
    def data_dir(self) -> Path:
        return self.project_root / "data"

    @property
    def database_path(self) -> Path:
        return self.data_dir / self.database_filename

    @property
    def theme_path(self) -> Path:
        return self.project_root / "app" / "ui" / "theme" / self.theme_filename


config = AppConfig()
