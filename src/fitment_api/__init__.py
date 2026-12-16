"""Official Python SDK for Fitment API."""

from .client import AsyncFitmentClient, FitmentClient
from .config import (
    AUTH_METHOD_BEARER,
    AUTH_METHOD_X_API_KEY,
    AUTH_METHOD_X_API_TOKEN,
    DEFAULT_BASE_URL,
    DEMO_KEY,
    Config,
)
from .errors import (
    AuthenticationError,
    ConfigurationError,
    FitmentApiError,
    FitmentError,
    NetworkError,
    NotFoundError,
    RateLimitExceededError,
    ServerError,
    TimeoutError,
    ValidationError,
)
from .models import ApiResponse, RateLimit
from .services import (
    BATTERY_POLARITIES,
    BATTERY_ROLES,
    BATTERY_TRANSPORT_TYPES,
    BatteriesService,
    BatteryCategoryService,
    DiscoveryService,
    LampsService,
    MotoTiresService,
    StatsService,
    TiresService,
    WipersService,
)
from .transport import AsyncTransport, HttpxAsyncTransport, RawResponse, SyncTransport, UrllibTransport
from .version import __version__

__all__ = [
    "AUTH_METHOD_BEARER",
    "AUTH_METHOD_X_API_KEY",
    "AUTH_METHOD_X_API_TOKEN",
    "ApiResponse",
    "AsyncFitmentClient",
    "AsyncTransport",
    "AuthenticationError",
    "BATTERY_POLARITIES",
    "BATTERY_ROLES",
    "BATTERY_TRANSPORT_TYPES",
    "BatteriesService",
    "BatteryCategoryService",
    "Config",
    "ConfigurationError",
    "DEFAULT_BASE_URL",
    "DEMO_KEY",
    "DiscoveryService",
    "FitmentApiError",
    "FitmentClient",
    "FitmentError",
    "HttpxAsyncTransport",
    "LampsService",
    "MotoTiresService",
    "NetworkError",
    "NotFoundError",
    "RateLimit",
    "RateLimitExceededError",
    "RawResponse",
    "ServerError",
    "StatsService",
    "SyncTransport",
    "TimeoutError",
    "TiresService",
    "UrllibTransport",
    "ValidationError",
    "WipersService",
    "__version__",
]
