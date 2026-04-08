from __future__ import annotations

from collections.abc import Callable


class Router:
    def __init__(self) -> None:
        self._handlers: dict[str, Callable[[], None]] = {}
        self.current_route: str | None = None

    def register(self, route_name: str, handler: Callable[[], None]) -> None:
        self._handlers[route_name] = handler

    def navigate(self, route_name: str) -> None:
        if route_name not in self._handlers:
            raise KeyError(f"Route not registered: {route_name}")
        self.current_route = route_name
        self._handlers[route_name]()
