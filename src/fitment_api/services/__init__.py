"""Fitment API service modules."""

from .batteries import (
    BATTERY_POLARITIES,
    BATTERY_ROLES,
    BATTERY_TRANSPORT_TYPES,
    BatteriesService,
    BatteryCategoryService,
)
from .coverage import CoverageService
from .discovery import DiscoveryService
from .images import MAX_BATCH_ITEMS, ImagesService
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
    "CoverageService",
    "DiscoveryService",
    "ImagesService",
    "LampsService",
    "MAX_BATCH_ITEMS",
    "MotoTiresService",
    "StatsService",
    "TiresService",
    "WipersService",
]
