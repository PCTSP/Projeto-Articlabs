from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class SessionState:
    user_id: int
    username: str
    full_name: str
    role_name: str
