"""Service for Car Tires & Wheels Fitment API (/v1/tires)."""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Sequence, Union

from .base import BaseService


class TiresService(BaseService):
    prefix = "/v1/tires"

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

    def years(self, model_id: Union[int, str]) -> Any:
        return self._get(f"{self.prefix}/models/{self._seg(model_id, 'model_id')}/years")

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

    def modification(
        self,
        modification_id: Union[int, str],
        *,
        include: Optional[Union[str, Sequence[str]]] = None,
    ) -> Any:
        """Get full tire & wheel fitment card.

        Pass ``include="tires"`` or ``include="wheels"`` (or a sequence of section names)
        to return only specific sections.
        """
        include_param: Optional[str] = None
        if isinstance(include, str):
            include_param = include
        elif include is not None:
            include_param = ",".join(str(part).strip() for part in include if str(part).strip())
        return self._get(
            f"{self.prefix}/modifications/{self._seg(modification_id, 'modification_id')}",
            {"include": include_param},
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

    def by_size(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        """Alias for :meth:`search_by_tire_size` (`GET /v1/tires/by-size`)."""
        return self.search_by_tire_size(criteria, **kwargs)

    def search_by_wheel_size(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/by-wheel-size", params)

    def by_wheel_size(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        """Alias for :meth:`search_by_wheel_size` (`GET /v1/tires/by-wheel-size`)."""
        return self.search_by_wheel_size(criteria, **kwargs)
