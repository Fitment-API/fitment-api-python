"""Service for global catalog statistics (/v1/_stats)."""

from __future__ import annotations

from typing import Any

from .base import BaseService


class StatsService(BaseService):
    prefix = "/v1/_stats"

    def all(self) -> Any:
        return self._get(self.prefix)
