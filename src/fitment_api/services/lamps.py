"""Service for Automotive Lamps Fitment API (/v1/lamps)."""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Union

from ..errors import ConfigurationError
from .base import BaseService

LAMP_VEHICLE_TYPES = ("car", "truck", "moto")
_VALID_VEHICLE_TYPES = frozenset(LAMP_VEHICLE_TYPES)


class LampVehicleService:
    """Vehicle-type-scoped helper for Lamps API (e.g. `client.lamps.car`)."""

    def __init__(self, parent: "LampsService", vehicle_type: str) -> None:
        self._parent = parent
        self._vehicle_type = vehicle_type

    def brands(
        self,
        *,
        q: Optional[str] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Any:
        return self._parent.brands(
            vehicle_type=self._vehicle_type,
            q=q,
            page=page,
            limit=limit,
            offset=offset,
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
        return self._parent.models(
            brand_id,
            vehicle_type=self._vehicle_type,
            q=q,
            page=page,
            limit=limit,
            offset=offset,
        )

    def search(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        params["vehicle_type"] = self._vehicle_type
        return self._parent.search(params)

    def search_by_lamp(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        params["vehicle_type"] = self._vehicle_type
        return self._parent.search_by_lamp(params)

    def by_lamp(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        return self.search_by_lamp(criteria, **kwargs)


class LampsService(BaseService):
    prefix = "/v1/lamps"

    def __init__(self, client: Any) -> None:
        super().__init__(client)
        self.car = LampVehicleService(self, "car")
        self.truck = LampVehicleService(self, "truck")
        self.moto = LampVehicleService(self, "moto")

    @staticmethod
    def _validate_vehicle_type(vehicle_type: Optional[str]) -> Optional[str]:
        if vehicle_type is None:
            return None
        if not isinstance(vehicle_type, str):
            raise ConfigurationError("Lamp vehicle_type must be a string.")
        normalized = vehicle_type.strip().lower()
        if normalized not in _VALID_VEHICLE_TYPES:
            allowed = ", ".join(LAMP_VEHICLE_TYPES)
            raise ConfigurationError(
                f'Unsupported lamp vehicle_type "{vehicle_type}". Allowed types: {allowed}.'
            )
        return normalized

    def positions(
        self, *, position_group_id: Optional[int] = None, q: Optional[str] = None
    ) -> Any:
        return self._get(
            f"{self.prefix}/positions",
            {"position_group_id": position_group_id, "q": q},
        )

    def brands(
        self,
        *,
        vehicle_type: Optional[str] = None,
        q: Optional[str] = None,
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
                "page": page,
                "limit": limit,
                "offset": offset,
            },
        )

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
        offset: Optional[int] = None,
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
                "offset": offset,
            },
        )

    def modification(
        self,
        modification_id: Union[int, str],
        *,
        position_group_id: Optional[int] = None,
        position_id: Optional[int] = None,
        technology_id: Optional[int] = None,
        ece_code: Optional[str] = None,
        bulb_base: Optional[str] = None,
    ) -> Any:
        return self._get(
            f"{self.prefix}/modifications/{self._seg(modification_id, 'modification_id')}",
            {
                "position_group_id": position_group_id,
                "position_id": position_id,
                "technology_id": technology_id,
                "ece_code": ece_code,
                "bulb_base": bulb_base,
            },
        )

    def search(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        if "vehicle_type" in params and params["vehicle_type"] is not None:
            params["vehicle_type"] = self._validate_vehicle_type(params["vehicle_type"])
        return self._get(f"{self.prefix}/search", params)

    def search_by_lamp(
        self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any
    ) -> Any:
        """Reverse lookup: find vehicles using a specific ECE code, bulb base, position, or technology."""
        params: Dict[str, Any] = dict(criteria or {})
        params.update(kwargs)
        if "vehicle_type" in params and params["vehicle_type"] is not None:
            params["vehicle_type"] = self._validate_vehicle_type(params["vehicle_type"])
        return self._get(f"{self.prefix}/by-lamp", params)

    def by_lamp(self, criteria: Optional[Mapping[str, Any]] = None, **kwargs: Any) -> Any:
        """Alias for :meth:`search_by_lamp` (`GET /v1/lamps/by-lamp`)."""
        return self.search_by_lamp(criteria, **kwargs)
