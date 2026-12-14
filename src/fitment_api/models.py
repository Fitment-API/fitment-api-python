"""Response and rate-limit models for the Fitment API Python SDK."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterator, Mapping, Optional


@dataclass(frozen=True)
class RateLimit:
    """Rate-limit and cache metadata extracted from Fitment API response headers."""

    limit: Optional[int] = None
    remaining: Optional[int] = None
    reset_timestamp: Optional[int] = None
    cache_status: Optional[str] = None
    is_demo: bool = False

    @property
    def reset_at(self) -> Optional[datetime]:
        if self.reset_timestamp is None:
            return None
        return datetime.fromtimestamp(self.reset_timestamp, tz=timezone.utc)


class ApiResponse:
    """Developer-friendly wrapper around a Fitment API JSON response."""

    def __init__(
        self,
        data: Dict[str, Any],
        status_code: int,
        headers: Mapping[str, str],
        rate_limit: RateLimit,
    ) -> None:
        self.data: Dict[str, Any] = data
        self.status_code: int = status_code
        self.headers: Dict[str, str] = dict(headers)
        self.rate_limit: RateLimit = rate_limit

    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve a value by key or dot-notation path (e.g. 'car.brand.name')."""
        if key in self.data:
            return self.data[key]
        current: Any = self.data
        for segment in key.split("."):
            if isinstance(current, dict) and segment in current:
                current = current[segment]
            else:
                return default
        return current

    def __getitem__(self, key: str) -> Any:
        return self.data[key]

    def __contains__(self, key: object) -> bool:
        return key in self.data

    def __iter__(self) -> Iterator[str]:
        return iter(self.data)

    def __len__(self) -> int:
        return len(self.data)

    def __repr__(self) -> str:
        return f"ApiResponse(status_code={self.status_code}, keys={list(self.data.keys())!r})"
