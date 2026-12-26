"""Service for Motorcycle Tires Fitment API (/v1/moto-tires)."""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Union

from .base import BaseService


class MotoTiresService(BaseService):
    prefix = "/v1/moto-tires"

    def brands(
        self,
        *,
        q: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/brands",
            {"q": q, "page": page, "limit": limit, "offset": offset},
        )

    def models(
        self,
        brand_id: Union[int, str],
        *,
        q: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/brands/{self._seg(brand_id, 'brand_id')}/models",
            {"q": q, "page": page, "limit": limit, "offset": offset},
        )

    def modifications(
        self,
        model_id: Union[int, str],
        *,
        year: Optional[Union[int, str]] = None,
        q: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/models/{self._seg(model_id, 'model_id')}/modifications",
            {"year": year, "q": q, "page": page, "limit": limit, "offset": offset},
        )

    def modification(self, modification_id: Union[int, str]) -> Any:
        return self._get(
            f"{self.prefix}/modifications/{self._seg(modification_id, 'modification_id')}"
        )

    def search(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/search", params)

    def search_by_size(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/by-size", params)

    def by_size(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        """Alias for :meth:`search_by_size` (`GET /v1/moto-tires/by-size`)."""
        return self.search_by_size(criteria, **kwargs)
