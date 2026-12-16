"""Fitment API service modules."""

from .batteries import (
    BATTERY_POLARITIES,
    BATTERY_ROLES,
    BATTERY_TRANSPORT_TYPES,
    BatteriesService,
    BatteryCategoryService,
)
from .discovery import DiscoveryService
from .lamps import LampsService
from .moto_tires import MotoTiresService
from .stats import StatsService
from .tires import TiresService
from .wipers import WipersService

__all__ = [
    "BATTERY_POLARITIES",
    "BATTERY_ROLES",
    "BATTERY_TRANSPORT_TYPES",
    "BatteriesService",
    "BatteryCategoryService",
    "DiscoveryService",
    "LampsService",
    "MotoTiresService",
    "StatsService",
    "TiresService",
    "WipersService",
]
