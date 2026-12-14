"""Service for Batteries Fitment API (/v1/batteries)."""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Union

from ..errors import ConfigurationError
from .base import BaseService

BATTERY_TRANSPORT_TYPES = ("car", "moto", "truck", "boat")
_VALID_TYPES = frozenset(BATTERY_TRANSPORT_TYPES)
_TRANSPORT_TYPE_ALIASES = {"cars": "car"}

BATTERY_ROLES = ("main", "start_stop", "conventional", "auxiliary", "backup", "other")
BATTERY_POLARITIES = ("right", "left", "right_narrow", "left_narrow", "other")


class BatteryCategoryService:
    """Transport-type-scoped helper for Batteries API (e.g. `client.batteries.car`)."""

    def __init__(self, parent: "BatteriesService", transport_type: str) -> None:
        self._parent = parent
        self._type = transport_type

    def brands(
        self,
        *,
        q: Optional[str] = None,
        year: Optional[int] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        return self._parent.brands(
            self._type, q=q, year=year, page=page, limit=limit, offset=offset
        )

    def brand(self, brand_id: Union[int, str]) -> Any:
        return self._parent.brand(self._type, brand_id)

    def models(
        self,
        brand_id: Union[int, str],
        *,
        q: Optional[str] = None,
        model_group: Optional[str] = None,
        year: Optional[int] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        return self._parent.models(
            self._type,
            brand_id,
            q=q,
            model_group=model_group,
            year=year,
            page=page,
            limit=limit,
            offset=offset,
        )

    def model(self, model_id: Union[int, str]) -> Any:
        return self._parent.model(self._type, model_id)

    def modifications(
        self,
        model_id: Union[int, str],
        *,
        q: Optional[str] = None,
        year: Optional[int] = None,
        fuel_type: Optional[str] = None,
        body_type: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        return self._parent.modifications(
            self._type,
            model_id,
            q=q,
            year=year,
            fuel_type=fuel_type,
            body_type=body_type,
            page=page,
            limit=limit,
            offset=offset,
        )

    def modification(
        self,
        modification_id: Union[int, str],
        *,
        role: Optional[str] = None,
        technology: Optional[str] = None,
    ) -> Any:
        return self._parent.modification(
            self._type, modification_id, role=role, technology=technology
        )

    def search(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        return self._parent.search(self._type, criteria, **kwargs)

    def search_by_battery(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        return self._parent.search_by_battery(self._type, criteria, **kwargs)

    def by_battery(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        return self._parent.by_battery(self._type, criteria, **kwargs)


class BatteriesService(BaseService):
    prefix = "/v1/batteries"

    def __init__(self, client: Any) -> None:
        super().__init__(client)
        self.car = BatteryCategoryService(self, "car")
        # Backwards-compatible alias for v1.0.0 callers using `client.batteries.cars`.
        self.cars = self.car
        self.moto = BatteryCategoryService(self, "moto")
        self.truck = BatteryCategoryService(self, "truck")
        self.boat = BatteryCategoryService(self, "boat")

    @staticmethod
    def _assert_valid_type(transport_type: str) -> str:
        if not isinstance(transport_type, str):
            raise ConfigurationError("Battery transport type must be a string.")
        normalized = transport_type.strip().lower()
        normalized = _TRANSPORT_TYPE_ALIASES.get(normalized, normalized)
        if normalized not in _VALID_TYPES:
            allowed = ", ".join(BATTERY_TRANSPORT_TYPES)
            raise ConfigurationError(
                f'Unsupported battery transport type "{transport_type}". Allowed types: {allowed}.'
            )
        return normalized

    def info(self) -> Any:
        return self._get(self.prefix)

    def transport_types(self) -> Any:
        return self._get(f"{self.prefix}/transport-types")

    def brands(
        self,
        transport_type: str,
        *,
        q: Optional[str] = None,
        year: Optional[int] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        t = self._assert_valid_type(transport_type)
        return self._get(
            f"{self.prefix}/{t}/brands",
            {"q": q, "year": year, "page": page, "limit": limit, "offset": offset},
        )

    def brand(self, transport_type: str, brand_id: Union[int, str]) -> Any:
        t = self._assert_valid_type(transport_type)
        return self._get(f"{self.prefix}/{t}/brands/{self._seg(brand_id, 'brand_id')}")

    def models(
        self,
        transport_type: str,
        brand_id: Union[int, str],
        *,
        q: Optional[str] = None,
        model_group: Optional[str] = None,
        year: Optional[int] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        t = self._assert_valid_type(transport_type)
        return self._get(
            f"{self.prefix}/{t}/brands/{self._seg(brand_id, 'brand_id')}/models",
            {
                "q": q,
                "model_group": model_group,
                "year": year,
                "page": page,
                "limit": limit,
                "offset": offset,
            },
        )

    def model(self, transport_type: str, model_id: Union[int, str]) -> Any:
        t = self._assert_valid_type(transport_type)
        return self._get(f"{self.prefix}/{t}/models/{self._seg(model_id, 'model_id')}")

    def modifications(
        self,
        transport_type: str,
        model_id: Union[int, str],
        *,
        q: Optional[str] = None,
        year: Optional[int] = None,
        fuel_type: Optional[str] = None,
        body_type: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        t = self._assert_valid_type(transport_type)
        return self._get(
            f"{self.prefix}/{t}/models/{self._seg(model_id, 'model_id')}/modifications",
            {
                "q": q,
                "year": year,
                "fuel_type": fuel_type,
                "body_type": body_type,
                "page": page,
                "limit": limit,
                "offset": offset,
            },
        )

    def modification(
        self,
        transport_type: str,
        modification_id: Union[int, str],
        *,
        role: Optional[str] = None,
        technology: Optional[str] = None,
    ) -> Any:
        t = self._assert_valid_type(transport_type)
        return self._get(
            f"{self.prefix}/{t}/modifications/{self._seg(modification_id, 'modification_id')}",
            {"role": role, "technology": technology},
        )

    def search(
        self,
        transport_type: str,
        criteria: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> Any:
        t = self._assert_valid_type(transport_type)
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/{t}/search", params)

    def search_by_battery(
        self,
        transport_type: str,
        criteria: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> Any:
        """Reverse lookup: find vehicles compatible with specific battery specs."""
        t = self._assert_valid_type(transport_type)
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        return self._get(f"{self.prefix}/{t}/by-battery", params)

    def by_battery(
        self,
        transport_type: str,
        criteria: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> Any:
        """Alias for :meth:`search_by_battery` (`GET /v1/batteries/{type}/by-battery`)."""
        return self.search_by_battery(transport_type, criteria, **kwargs)
