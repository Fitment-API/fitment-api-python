"""Service for Batteries Fitment API (/v1/batteries)."""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Union

from ..errors import ConfigurationError
from .base import BaseService

BATTERY_VEHICLE_TYPES = ("car", "moto", "truck", "boat")
_VALID_VEHICLE_TYPES = frozenset(BATTERY_VEHICLE_TYPES)

BATTERY_ROLES = ("main", "start_stop", "conventional", "auxiliary", "backup", "other")
BATTERY_POLARITIES = ("right", "left", "right_narrow", "left_narrow", "other")


class BatteryVehicleService:
    """Vehicle-type-scoped helper for Batteries API (e.g. `client.batteries.car`)."""

    def __init__(self, parent: "BatteriesService", vehicle_type: str) -> None:
        self._parent = parent
        self._vehicle_type = vehicle_type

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
            vehicle_type=self._vehicle_type,
            q=q,
            year=year,
            page=page,
            limit=limit,
            offset=offset,
        )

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
            brand_id,
            vehicle_type=self._vehicle_type,
            q=q,
            model_group=model_group,
            year=year,
            page=page,
            limit=limit,
            offset=offset,
        )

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
            model_id,
            vehicle_type=self._vehicle_type,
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
            modification_id,
            vehicle_type=self._vehicle_type,
            role=role,
            technology=technology,
        )

    def search(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        params["vehicle_type"] = self._vehicle_type
        return self._parent.search(params)

    def search_by_battery(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        params["vehicle_type"] = self._vehicle_type
        return self._parent.search_by_battery(params)

    def by_battery(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        return self.search_by_battery(criteria, **kwargs)


class BatteriesService(BaseService):
    prefix = "/v1/batteries"

    def __init__(self, client: Any) -> None:
        super().__init__(client)
        self.car = BatteryVehicleService(self, "car")
        self.moto = BatteryVehicleService(self, "moto")
        self.truck = BatteryVehicleService(self, "truck")
        self.boat = BatteryVehicleService(self, "boat")

    @staticmethod
    def _validate_vehicle_type(vehicle_type: Optional[str]) -> Optional[str]:
        if vehicle_type is None:
            return None
        if not isinstance(vehicle_type, str):
            raise ConfigurationError("Battery vehicle_type must be a string.")
        normalized = vehicle_type.strip().lower()
        if normalized not in _VALID_VEHICLE_TYPES:
            allowed = ", ".join(BATTERY_VEHICLE_TYPES)
            raise ConfigurationError(
                f'Unsupported battery vehicle_type "{vehicle_type}". Allowed types: {allowed}.'
            )
        return normalized

    def brands(
        self,
        *,
        vehicle_type: Optional[str] = None,
        q: Optional[str] = None,
        year: Optional[int] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        vt = self._validate_vehicle_type(vehicle_type)
        return self._get(
            f"{self.prefix}/brands",
            {
                "vehicle_type": vt,
                "q": q,
                "year": year,
                "page": page,
                "limit": limit,
                "offset": offset,
            },
        )

    def models(
        self,
        brand_id: Union[int, str],
        *,
        vehicle_type: Optional[str] = None,
        q: Optional[str] = None,
        model_group: Optional[str] = None,
        year: Optional[int] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        vt = self._validate_vehicle_type(vehicle_type)
        return self._get(
            f"{self.prefix}/brands/{self._seg(brand_id, 'brand_id')}/models",
            {
                "vehicle_type": vt,
                "q": q,
                "model_group": model_group,
                "year": year,
                "page": page,
                "limit": limit,
                "offset": offset,
            },
        )

    def modifications(
        self,
        model_id: Union[int, str],
        *,
        vehicle_type: Optional[str] = None,
        q: Optional[str] = None,
        year: Optional[int] = None,
        fuel_type: Optional[str] = None,
        body_type: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        vt = self._validate_vehicle_type(vehicle_type)
        return self._get(
            f"{self.prefix}/models/{self._seg(model_id, 'model_id')}/modifications",
            {
                "vehicle_type": vt,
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
        modification_id: Union[int, str],
        *,
        vehicle_type: Optional[str] = None,
        role: Optional[str] = None,
        technology: Optional[str] = None,
    ) -> Any:
        vt = self._validate_vehicle_type(vehicle_type)
        return self._get(
            f"{self.prefix}/modifications/{self._seg(modification_id, 'modification_id')}",
            {"vehicle_type": vt, "role": role, "technology": technology},
        )

    def search(
        self,
        criteria: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        if "vehicle_type" in params and params["vehicle_type"] is not None:
            params["vehicle_type"] = self._validate_vehicle_type(params["vehicle_type"])
        return self._get(f"{self.prefix}/search", params)

    def search_by_battery(
        self,
        criteria: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> Any:
        """Reverse lookup: find vehicles compatible with specific battery specs."""
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        if "vehicle_type" in params and params["vehicle_type"] is not None:
            params["vehicle_type"] = self._validate_vehicle_type(params["vehicle_type"])
        return self._get(f"{self.prefix}/by-battery", params)

    def by_battery(
        self,
        criteria: Optional[Mapping[str, Any]] = None,
        **kwargs: Any,
    ) -> Any:
        """Alias for :meth:`search_by_battery` (`GET /v1/batteries/by-battery`)."""
        return self.search_by_battery(criteria, **kwargs)
