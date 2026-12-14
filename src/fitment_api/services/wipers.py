"""Service for Windshield Wipers Fitment API (/v1/wipers)."""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Union

from .base import BaseService


class WipersService(BaseService):
    prefix = "/v1/wipers"

    def info(self) -> Any:
        return self._get(self.prefix)

    def mounts(self) -> Any:
        return self._get(f"{self.prefix}/mounts")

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

    def brand(self, brand_id: Union[int, str]) -> Any:
        return self._get(f"{self.prefix}/brands/{self._seg(brand_id, 'brand_id')}")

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

    def model(self, model_id: Union[int, str]) -> Any:
        return self._get(f"{self.prefix}/models/{self._seg(model_id, 'model_id')}")

    def modifications(
        self,
        model_id: Union[int, str],
        *,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/models/{self._seg(model_id, 'model_id')}/modifications",
            {"page": page, "limit": limit, "offset": offset},
        )

    def modification(self, modification_id: Union[int, str]) -> Any:
        return self._get(
            f"{self.prefix}/modifications/{self._seg(modification_id, 'modification_id')}"
        )

    def search(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/search", params)
