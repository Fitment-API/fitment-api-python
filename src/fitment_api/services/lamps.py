"""Service for Automotive Lamps Fitment API (/v1/lamps)."""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Union

from .base import BaseService


class LampsService(BaseService):
    prefix = "/v1/lamps"

    def info(self) -> Any:
        return self._get(self.prefix)

    def vehicle_kinds(self) -> Any:
        return self._get(f"{self.prefix}/vehicle-kinds")

    def positions(
        self, *, pos_id: Optional[int] = None, q: Optional[str] = None
    ) -> Any:
        return self._get(f"{self.prefix}/positions", {"pos_id": pos_id, "q": q})

    def technologies(self) -> Any:
        return self._get(f"{self.prefix}/technologies")

    def brands(
        self,
        *,
        kind_id: Union[int, str] = 1,
        q: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/brands",
            {"kind_id": kind_id, "q": q, "page": page, "limit": limit},
        )

    def brand(self, brand_id: Union[int, str], *, kind_id: Union[int, str] = 1) -> Any:
        return self._get(
            f"{self.prefix}/brands/{self._seg(brand_id, 'brand_id')}",
            {"kind_id": kind_id},
        )

    def models(
        self,
        brand_id: Union[int, str],
        *,
        kind_id: Union[int, str] = 1,
        q: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/brands/{self._seg(brand_id, 'brand_id')}/models",
            {"kind_id": kind_id, "q": q, "page": page, "limit": limit},
        )

    def model(self, model_id: Union[int, str]) -> Any:
        return self._get(f"{self.prefix}/models/{self._seg(model_id, 'model_id')}")

    def modifications(
        self,
        model_id: Union[int, str],
        *,
        year: Optional[int] = None,
        year_from: Optional[int] = None,
        year_to: Optional[int] = None,
        q: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/models/{self._seg(model_id, 'model_id')}/modifications",
            {
                "year": year,
                "year_from": year_from,
                "year_to": year_to,
                "q": q,
                "page": page,
                "limit": limit,
            },
        )

    def modification(
        self,
        modification_id: Union[int, str],
        *,
        use_id: Optional[int] = None,
        technology_id: Optional[int] = None,
        pos_id: Optional[int] = None,
        ece_code: Optional[str] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/modifications/{self._seg(modification_id, 'modification_id')}",
            {
                "use_id": use_id,
                "technology_id": technology_id,
                "pos_id": pos_id,
                "ece_code": ece_code,
            },
        )

    def lamps(
        self,
        modification_id: Union[int, str],
        *,
        use_id: Optional[int] = None,
        technology_id: Optional[int] = None,
        pos_id: Optional[int] = None,
        ece_code: Optional[str] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/modifications/{self._seg(modification_id, 'modification_id')}/lamps",
            {
                "use_id": use_id,
                "technology_id": technology_id,
                "pos_id": pos_id,
                "ece_code": ece_code,
            },
        )

    def search(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/search", params)

    def search_by_lamp(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/by-lamp", params)
