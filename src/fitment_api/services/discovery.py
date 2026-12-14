"""Service for API discovery, OpenAPI schema, and API key introspection."""

from __future__ import annotations

from typing import Any

from .base import BaseService


class DiscoveryService(BaseService):
    prefix = ""

    def root(self) -> Any:
        return self._get("/")

    def v1(self) -> Any:
        return self._get("/v1")

    def openapi(self) -> Any:
        return self._get("/openapi.json")

    def me(self) -> Any:
        return self._get("/v1/me")
