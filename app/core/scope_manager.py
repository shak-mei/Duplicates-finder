from __future__ import annotations
from pathlib import Path


class ScopeManager:
    _instance: "ScopeManager | None" = None

    def __new__(cls) -> "ScopeManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._paths: list[Path] = []
        return cls._instance

    def add_path(self, p: Path) -> None:
        if p not in self._paths:
            self._paths.append(p)

    def remove_path(self, p: Path) -> None:
        if p in self._paths:
            self._paths.remove(p)

    def get_paths(self) -> list[Path]:
        return list(self._paths)

    def clear(self) -> None:
        self._paths.clear()
