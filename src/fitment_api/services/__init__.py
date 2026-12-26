"""Fitment API service modules."""

from .batteries import (
    BATTERY_POLARITIES,
    BATTERY_ROLES,
    BATTERY_VEHICLE_TYPES,
    BatteriesService,
    BatteryVehicleService,
)
from .discovery import DiscoveryService
from .lamps import LAMP_VEHICLE_TYPES, LampsService, LampVehicleService
from .moto_tires import MotoTiresService
from .stats import StatsService
from .tires import TiresService
from .wipers import WipersService

__all__ = [
    "BATTERY_POLARITIES",
    "BATTERY_ROLES",
    "BATTERY_VEHICLE_TYPES",
    "BatteriesService",
    "BatteryVehicleService",
    "DiscoveryService",
    "LAMP_VEHICLE_TYPES",
    "LampVehicleService",
    "LampsService",
    "MotoTiresService",
    "StatsService",
    "TiresService",
    "WipersService",
]
