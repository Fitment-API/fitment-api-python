"""Service for Car Tires & Wheels Fitment API (/v1/tires)."""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Union

from .base import BaseService


class TiresService(BaseService):
    prefix = "/v1/tires"

    def info(self) -> Any:
        return self._get(self.prefix)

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

    def years(self, model_id: Union[int, str]) -> Any:
        return self._get(f"{self.prefix}/models/{self._seg(model_id, 'model_id')}/years")

    def modifications_by_year(
        self,
        model_id: Union[int, str],
        year: Union[int, str],
        *,
        q: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/models/{self._seg(model_id, 'model_id')}/years/{self._seg(year, 'year')}/modifications",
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

    def tires(self, modification_id: Union[int, str]) -> Any:
        return self._get(
            f"{self.prefix}/modifications/{self._seg(modification_id, 'modification_id')}/tires"
        )

    def wheels(self, modification_id: Union[int, str]) -> Any:
        return self._get(
            f"{self.prefix}/modifications/{self._seg(modification_id, 'modification_id')}/wheels"
        )

    def search(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/search", params)

    def search_by_tire_size(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/by-size", params)

    def search_by_wheel_size(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/by-wheel-size", params)
