"""Synchronous and asynchronous Fitment API clients."""

from __future__ import annotations

import asyncio
import json
import time
from typing import Any, AsyncIterator, Awaitable, Callable, Iterator, Mapping, Optional, Union

from .config import Config, validate_timeout
from .errors import ConfigurationError, FitmentApiError, NetworkError
from .models import ApiResponse, RateLimit
from .services import (
    BatteriesService,
    CoverageService,
    DiscoveryService,
    ImagesService,
    LampsService,
    MotoTiresService,
    StatsService,
    TiresService,
    WipersService,
)
from .transport import (
    RETRYABLE_STATUS_CODES,
    AsyncTransport,
    HttpxAsyncTransport,
    SyncTransport,
    UrllibTransport,
    build_auth_headers,
    build_url,
    compute_backoff_seconds,
    parse_retry_after,
    raise_for_api_error,
    to_api_response,
    validate_method,
)


def _resolve_config(
    config_or_api_key: Union[Config, str, None], kwargs: Mapping[str, Any]
) -> Config:
    if isinstance(config_or_api_key, Config):
        if kwargs:
            raise ConfigurationError("Do not pass keyword options alongside a Config instance.")
        return config_or_api_key
    if isinstance(config_or_api_key, str):
        return Config(api_key=config_or_api_key, **kwargs)
    if config_or_api_key is None:
        return Config(**kwargs)
    raise ConfigurationError("First argument must be a Config instance, an API key string, or None.")


def _should_stop_pagination(data: Mapping[str, Any], current_page: int) -> bool:
    meta = data.get("meta") if isinstance(data.get("meta"), Mapping) else {}
    total_pages = meta.get("pages")
    if total_pages is None:
        total_pages = meta.get("total_pages")
    if total_pages is None:
        total_pages = data.get("pages")
    if total_pages is None:
        total_pages = data.get("total_pages")

    if isinstance(total_pages, int) and not isinstance(total_pages, bool):
        if current_page >= total_pages:
            return True
        return False

    if meta.get("has_more") is False or data.get("has_more") is False:
        return True

    total = meta.get("total")
    if total is None:
        total = meta.get("total_items")
    if total is None:
        total = data.get("total")
    if total is None:
        total = data.get("total_items")

    limit = meta.get("limit", data.get("limit"))
    if (
        isinstance(total, int)
        and not isinstance(total, bool)
        and isinstance(limit, int)
        and not isinstance(limit, bool)
        and limit > 0
    ):
        if current_page * limit >= total:
            return True
        return False

    if total_pages is None and meta.get("has_more") is None and data.get("has_more") is None:
        return True
    return False


class _ServiceMixin:
    """Provides lazy-initialized service accessors for both sync and async clients."""

    _tires: Optional[TiresService] = None
    _moto_tires: Optional[MotoTiresService] = None
    _wipers: Optional[WipersService] = None
    _batteries: Optional[BatteriesService] = None
    _lamps: Optional[LampsService] = None
    _images: Optional[ImagesService] = None
    _coverage: Optional[CoverageService] = None
    _stats: Optional[StatsService] = None
    _discovery: Optional[DiscoveryService] = None

    @property
    def tires(self) -> TiresService:
        if self._tires is None:
            self._tires = TiresService(self)
        return self._tires

    @property
    def moto_tires(self) -> MotoTiresService:
        if self._moto_tires is None:
            self._moto_tires = MotoTiresService(self)
        return self._moto_tires

    @property
    def wipers(self) -> WipersService:
        if self._wipers is None:
            self._wipers = WipersService(self)
        return self._wipers

    @property
    def batteries(self) -> BatteriesService:
        if self._batteries is None:
            self._batteries = BatteriesService(self)
        return self._batteries

    @property
    def lamps(self) -> LampsService:
        if self._lamps is None:
            self._lamps = LampsService(self)
        return self._lamps

    @property
    def images(self) -> ImagesService:
        if self._images is None:
            self._images = ImagesService(self)
        return self._images

    @property
    def coverage(self) -> CoverageService:
        if self._coverage is None:
            self._coverage = CoverageService(self)
        return self._coverage

    @property
    def stats(self) -> StatsService:
        if self._stats is None:
            self._stats = StatsService(self)
        return self._stats

    @property
    def discovery(self) -> DiscoveryService:
        if self._discovery is None:
            self._discovery = DiscoveryService(self)
        return self._discovery


class FitmentClient(_ServiceMixin):
    """Official synchronous Python client for Fitment API (zero required dependencies)."""

    def __init__(
        self,
        config_or_api_key: Union[Config, str, None] = None,
        *,
        transport: Optional[SyncTransport] = None,
        **options: Any,
    ) -> None:
        self.config = _resolve_config(config_or_api_key, options)
        self._transport: SyncTransport = transport or UrllibTransport(self.config)
        self._last_rate_limit: Optional[RateLimit] = None
        self._last_response: Optional[ApiResponse] = None

    @classmethod
    def demo(
        cls, *, transport: Optional[SyncTransport] = None, **options: Any
    ) -> "FitmentClient":
        """Create a preconfigured client operating in free demo mode."""
        return cls(Config.demo(**options), transport=transport)

    @property
    def last_rate_limit(self) -> Optional[RateLimit]:
        return self._last_rate_limit

    @property
    def last_response(self) -> Optional[ApiResponse]:
        return self._last_response

    def me(self) -> ApiResponse:
        """Inspect current API key permissions, allowed modules, and remaining quota."""
        return self.discovery.me()  # type: ignore[no-any-return]

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Mapping[str, Any]] = None,
        json_body: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        timeout: Optional[float] = None,
    ) -> ApiResponse:
        req_method = validate_method(method)
        url = build_url(self.config.base_url, path, params)
        req_headers = build_auth_headers(self.config, headers)

        encoded_body: Optional[bytes] = None
        if json_body is not None:
            encoded_body = json.dumps(json_body, ensure_ascii=False).encode("utf-8")
            for existing in [k for k in req_headers if k.lower() == "content-type"]:
                del req_headers[existing]
            req_headers["Content-Type"] = "application/json; charset=utf-8"

        req_timeout = validate_timeout(timeout) if timeout is not None else self.config.timeout
        max_attempts = 1 + self.config.retry_attempts
        attempt = 0

        while True:
            attempt += 1
            try:
                raw = self._transport.send(req_method, url, req_headers, encoded_body, req_timeout)
            except NetworkError:
                if attempt >= max_attempts:
                    raise
                delay = compute_backoff_seconds(attempt, self.config.retry_delay_ms, None)
                if delay > 0:
                    time.sleep(delay)
                continue

            api_resp = to_api_response(raw)
            self._last_rate_limit = api_resp.rate_limit
            self._last_response = api_resp

            if 200 <= raw.status_code < 300:
                return api_resp

            if raw.status_code in RETRYABLE_STATUS_CODES and attempt < max_attempts:
                retry_after = parse_retry_after(raw.headers)
                delay = compute_backoff_seconds(attempt, self.config.retry_delay_ms, retry_after)
                if delay > 0:
                    time.sleep(delay)
                continue

            raise_for_api_error(raw, api_resp.data, api_resp.rate_limit)

    def paginate(
        self,
        fetcher: Callable[[int], ApiResponse],
        *,
        start_page: int = 1,
        max_pages: Optional[int] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Yield items transparently across paginated list endpoints."""
        current_page = max(1, start_page)
        fetched = 0

        while True:
            if max_pages is not None and fetched >= max_pages:
                break
            response = fetcher(current_page)
            fetched += 1

            items = response.data.get("items")
            if not isinstance(items, list) or not items:
                break

            for item in items:
                yield item

            if _should_stop_pagination(response.data, current_page):
                break
            current_page += 1

    def close(self) -> None:
        self._transport.close()

    def __enter__(self) -> "FitmentClient":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def __repr__(self) -> str:
        return f"FitmentClient(config={self.config!r})"


class AsyncFitmentClient(_ServiceMixin):
    """Official asynchronous Python client for Fitment API (`pip install fitment-api[async]`)."""

    def __init__(
        self,
        config_or_api_key: Union[Config, str, None] = None,
        *,
        transport: Optional[AsyncTransport] = None,
        **options: Any,
    ) -> None:
        self.config = _resolve_config(config_or_api_key, options)
        self._transport: AsyncTransport = transport or HttpxAsyncTransport(self.config)
        self._last_rate_limit: Optional[RateLimit] = None
        self._last_response: Optional[ApiResponse] = None

    @classmethod
    def demo(
        cls, *, transport: Optional[AsyncTransport] = None, **options: Any
    ) -> "AsyncFitmentClient":
        """Create a preconfigured async client operating in free demo mode."""
        return cls(Config.demo(**options), transport=transport)

    @property
    def last_rate_limit(self) -> Optional[RateLimit]:
        return self._last_rate_limit

    @property
    def last_response(self) -> Optional[ApiResponse]:
        return self._last_response

    async def me(self) -> ApiResponse:
        """Inspect current API key permissions, allowed modules, and remaining quota."""
        return await self.discovery.me()

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Mapping[str, Any]] = None,
        json_body: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        timeout: Optional[float] = None,
    ) -> ApiResponse:
        req_method = validate_method(method)
        url = build_url(self.config.base_url, path, params)
        req_headers = build_auth_headers(self.config, headers)

        encoded_body: Optional[bytes] = None
        if json_body is not None:
            encoded_body = json.dumps(json_body, ensure_ascii=False).encode("utf-8")
            for existing in [k for k in req_headers if k.lower() == "content-type"]:
                del req_headers[existing]
            req_headers["Content-Type"] = "application/json; charset=utf-8"

        req_timeout = validate_timeout(timeout) if timeout is not None else self.config.timeout
        max_attempts = 1 + self.config.retry_attempts
        attempt = 0

        while True:
            attempt += 1
            try:
                raw = await self._transport.send(req_method, url, req_headers, encoded_body, req_timeout)
            except NetworkError:
                if attempt >= max_attempts:
                    raise
                delay = compute_backoff_seconds(attempt, self.config.retry_delay_ms, None)
                if delay > 0:
                    await asyncio.sleep(delay)
                continue

            api_resp = to_api_response(raw)
            self._last_rate_limit = api_resp.rate_limit
            self._last_response = api_resp

            if 200 <= raw.status_code < 300:
                return api_resp

            if raw.status_code in RETRYABLE_STATUS_CODES and attempt < max_attempts:
                retry_after = parse_retry_after(raw.headers)
                delay = compute_backoff_seconds(attempt, self.config.retry_delay_ms, retry_after)
                if delay > 0:
                    await asyncio.sleep(delay)
                continue

            raise_for_api_error(raw, api_resp.data, api_resp.rate_limit)

    async def paginate(
        self,
        fetcher: Callable[[int], Awaitable[ApiResponse]],
        *,
        start_page: int = 1,
        max_pages: Optional[int] = None,
    ) -> AsyncIterator[Dict[str, Any]]:
        """Asynchronously yield items across paginated list endpoints."""
        current_page = max(1, start_page)
        fetched = 0

        while True:
            if max_pages is not None and fetched >= max_pages:
                break
            response = await fetcher(current_page)
            fetched += 1

            items = response.data.get("items")
            if not isinstance(items, list) or not items:
                break

            for item in items:
                yield item

            if _should_stop_pagination(response.data, current_page):
                break
            current_page += 1

    async def aclose(self) -> None:
        await self._transport.aclose()

    async def __aenter__(self) -> "AsyncFitmentClient":
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        await self.aclose()

    def __repr__(self) -> str:
        return f"AsyncFitmentClient(config={self.config!r})"


# Re-export FitmentApiError for type checkers inspecting client module
__all__ = ["AsyncFitmentClient", "FitmentClient", "FitmentApiError"]
