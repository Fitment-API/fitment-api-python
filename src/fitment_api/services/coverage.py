"""Service for unauthenticated Public Coverage API (/v1/coverage)."""

from __future__ import annotations

from typing import Any, Optional, Union

from .base import BaseService


class CoverageService(BaseService):
    prefix = "/v1/coverage"

    def brands(
        self,
        category: str,
        *,
        transport_type: Optional[str] = None,
        kind_id: Optional[Union[int, str]] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/{self._seg(category, 'category')}/brands",
            {"type": transport_type, "kind_id": kind_id},
        )

    def models(
        self,
        category: str,
        brand_id: Union[int, str],
        *,
        transport_type: Optional[str] = None,
        kind_id: Optional[Union[int, str]] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/{self._seg(category, 'category')}/brands/{self._seg(brand_id, 'brand_id')}/models",
            {"type": transport_type, "kind_id": kind_id},
        )

    def modifications(
        self,
        category: str,
        model_id: Union[int, str],
        *,
        transport_type: Optional[str] = None,
        kind_id: Optional[Union[int, str]] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/{self._seg(category, 'category')}/models/{self._seg(model_id, 'model_id')}/modifications",
            {"type": transport_type, "kind_id": kind_id},
        )
