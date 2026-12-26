"""Security-hardened HTTP transports (zero-dependency urllib + optional httpx)."""

from __future__ import annotations

import email.utils
import json
import random
import re
import socket
import ssl
import time
from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional, Protocol, Union
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urljoin, urlparse
from urllib.request import HTTPRedirectHandler, HTTPSHandler, HTTPHandler, Request, build_opener

from .config import (
    AUTH_METHOD_X_API_KEY,
    AUTH_METHOD_X_API_TOKEN,
    Config,
    validate_header_map,
)
from .errors import (
    AuthenticationError,
    ConfigurationError,
    FitmentApiError,
    NetworkError,
    NotFoundError,
    RateLimitExceededError,
    ServerError,
    TimeoutError,
    ValidationError,
)
from .models import ApiResponse, RateLimit

RETRYABLE_STATUS_CODES = frozenset({429, 502, 503, 504})
REDIRECT_STATUS_CODES = frozenset({301, 302, 303, 307, 308})
MAX_REDIRECTS = 3
MAX_RETRY_AFTER_SECONDS = 60.0
_CONTROL_CHARS = re.compile(r"[\r\n\x00]")
_HTTP_METHOD_RE = re.compile(r"^[!#$%&'*+\-.^_`|~0-9A-Za-z]+$")
_AUTH_HEADER_NAMES = frozenset({"authorization", "x-api-token", "x-api-key"})


@dataclass(frozen=True)
class RawResponse:
    """Low-level HTTP response returned by a transport."""

    status_code: int
    headers: Dict[str, str]
    body: str


class SyncTransport(Protocol):
    """Protocol for synchronous HTTP transports."""

    def send(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: Optional[bytes],
        timeout: float,
    ) -> RawResponse: ...

    def close(self) -> None: ...


class AsyncTransport(Protocol):
    """Protocol for asynchronous HTTP transports."""

    async def send(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: Optional[bytes],
        timeout: float,
    ) -> RawResponse: ...

    async def aclose(self) -> None: ...


def encode_path_segment(value: Union[str, int], param_name: str) -> str:
    """Validate and percent-encode a single URL path segment."""
    if value is None or isinstance(value, bool):
        raise ConfigurationError(
            f'Invalid path parameter "{param_name}": value must be a non-empty string or integer.'
        )
    text = str(value).strip()
    if text in ("", ".", ".."):
        raise ConfigurationError(
            f'Invalid path parameter "{param_name}": value cannot be empty or traversal segment.'
        )
    if _CONTROL_CHARS.search(text) or "/" in text or "\\" in text:
        raise ConfigurationError(
            f'Invalid path parameter "{param_name}": value must not contain slashes or control characters.'
        )
    return quote(text, safe="")


def validate_method(method: str) -> str:
    if not isinstance(method, str):
        raise ConfigurationError("HTTP method must be a string.")
    normalized = method.strip().upper()
    if not normalized or not _HTTP_METHOD_RE.match(normalized):
        raise ConfigurationError(f'Invalid HTTP method "{method}".')
    return normalized


def _set_header_ci(headers: Dict[str, str], name: str, value: str) -> None:
    target = name.lower()
    for existing in [k for k in headers if k.lower() == target]:
        del headers[existing]
    headers[name] = value


def _delete_header_ci(headers: Dict[str, str], name: str) -> None:
    target = name.lower()
    for existing in [k for k in headers if k.lower() == target]:
        del headers[existing]


def build_url(
    base_url: str, path: str, query_params: Optional[Mapping[str, Any]] = None
) -> str:
    """Build an absolute request URL with RFC 3986 query encoding."""
    if not isinstance(path, str):
        raise ConfigurationError("Request path must be a string.")
    if _CONTROL_CHARS.search(path) or "#" in path or "\\" in path:
        raise ConfigurationError(
            "Request path must not contain control characters, backslashes, or fragments."
        )
    path_only = path.split("?", 1)[0]
    if any(seg == ".." for seg in path_only.split("/")):
        raise ConfigurationError("Request path must not contain path traversal segments ('..').")

    clean_path = "/" + path.lstrip("/")
    url = base_url + clean_path

    if query_params:
        filtered: list[tuple[str, str]] = []
        for key, value in query_params.items():
            if not isinstance(key, str) or _CONTROL_CHARS.search(key):
                raise ConfigurationError(f'Invalid query parameter name "{key}".')
            if value is None or value == "":
                continue
            if isinstance(value, bool):
                serialized = "1" if value else "0"
            else:
                serialized = str(value)
            filtered.append((key, serialized))
        if filtered:
            query_str = urlencode(filtered, quote_via=quote)
            separator = "&" if "?" in url else "?"
            url = f"{url}{separator}{query_str}"

    return url


def build_auth_headers(
    config: Config, extra_headers: Optional[Mapping[str, str]] = None
) -> Dict[str, str]:
    """Build validated request headers with header-only authentication."""
    headers = dict(config.default_headers)
    if extra_headers:
        for name, value in validate_header_map(extra_headers).items():
            _set_header_ci(headers, name, value)

    api_key = config.api_key
    if api_key:
        for existing in [k for k in headers if k.lower() in _AUTH_HEADER_NAMES]:
            del headers[existing]
        if config.auth_method == AUTH_METHOD_X_API_TOKEN:
            headers["X-Api-Token"] = api_key
        elif config.auth_method == AUTH_METHOD_X_API_KEY:
            headers["X-Api-Key"] = api_key
        else:
            headers["Authorization"] = f"Bearer {api_key}"
    return headers


def _parse_optional_int(value: Optional[str]) -> Optional[int]:
    if value is None or not value.strip():
        return None
    try:
        return int(value.strip())
    except ValueError:
        return None


def parse_retry_after(headers: Mapping[str, str]) -> Optional[int]:
    raw = headers.get("retry-after")
    if not raw:
        return None
    try:
        val = int(raw.strip())
        return max(0, val)
    except ValueError:
        pass
    try:
        dt = email.utils.parsedate_to_datetime(raw)
        if dt is not None:
            return max(0, int(dt.timestamp() - time.time()))
    except (TypeError, ValueError):
        return None
    return None


def parse_rate_limit(headers: Mapping[str, str], data: Mapping[str, Any]) -> RateLimit:
    demo_header = (headers.get("x-demo-mode") or "").lower()
    is_demo = demo_header in ("1", "true") or data.get("demo_mode") in (True, 1)
    return RateLimit(
        limit=_parse_optional_int(headers.get("x-ratelimit-limit")),
        remaining=_parse_optional_int(headers.get("x-ratelimit-remaining")),
        reset_timestamp=_parse_optional_int(headers.get("x-ratelimit-reset")),
        cache_status=headers.get("x-cache"),
        is_demo=is_demo,
    )


def compute_backoff_seconds(
    attempt: int, base_delay_ms: int, retry_after_sec: Optional[int]
) -> float:
    if retry_after_sec is not None:
        return min(float(retry_after_sec), MAX_RETRY_AFTER_SECONDS)
    if base_delay_ms <= 0:
        return 0.0
    exponential = (base_delay_ms / 1000.0) * (2 ** (attempt - 1))
    jitter = random.uniform(0.0, exponential * 0.25)
    return min(exponential + jitter, MAX_RETRY_AFTER_SECONDS)


def parse_json_safely(raw_body: str) -> Dict[str, Any]:
    if not raw_body.strip():
        return {}
    try:
        parsed = json.loads(raw_body)
    except (json.JSONDecodeError, ValueError):
        return {}
    if isinstance(parsed, dict):
        return parsed
    return {"data": parsed}


def raise_for_api_error(
    raw: RawResponse, data: Dict[str, Any], rate_limit: RateLimit
) -> None:
    status = raw.status_code
    message = f"API request failed with HTTP status {status}"
    error_type: Optional[str] = None
    parameter: Optional[str] = None
    validation_errors: Any = []

    err_field = data.get("error")
    if isinstance(err_field, dict):
        if isinstance(err_field.get("message"), str) and err_field["message"].strip():
            message = err_field["message"]
        if isinstance(err_field.get("type"), str) and err_field["type"].strip():
            error_type = err_field["type"].strip()
        if isinstance(err_field.get("parameter"), str) and err_field["parameter"].strip():
            parameter = err_field["parameter"].strip()
        if isinstance(err_field.get("errors"), (dict, list)):
            validation_errors = err_field["errors"]
    elif isinstance(err_field, str) and err_field.strip():
        message = err_field
    elif isinstance(data.get("message"), str) and data["message"].strip():
        message = data["message"]

    common = {
        "status_code": status,
        "error_type": error_type,
        "parameter": parameter,
        "raw_body": raw.body,
        "data": data,
        "headers": raw.headers,
        "rate_limit": rate_limit,
    }

    if status in (401, 403):
        raise AuthenticationError(message, **common)
    if status == 429:
        raise RateLimitExceededError(
            message, retry_after_seconds=parse_retry_after(raw.headers), **common
        )
    if status == 404:
        raise NotFoundError(message, **common)
    if status in (400, 422):
        raise ValidationError(message, errors=validation_errors, **common)
    if status >= 500:
        raise ServerError(message, **common)
    raise FitmentApiError(message, **common)


def to_api_response(raw: RawResponse) -> ApiResponse:
    data = parse_json_safely(raw.body)
    rate_limit = parse_rate_limit(raw.headers, data)
    return ApiResponse(
        data=data,
        status_code=raw.status_code,
        headers=raw.headers,
        rate_limit=rate_limit,
    )


def _assert_same_origin(target_url: str, allowed_origin: str) -> None:
    if _CONTROL_CHARS.search(target_url):
        raise NetworkError("Refused URL containing control characters.", retryable=False)
    parsed = urlparse(target_url)
    target_origin = f"{parsed.scheme}://{parsed.netloc.lower()}"
    if target_origin != allowed_origin:
        raise NetworkError(
            f'Refused cross-origin redirect from "{allowed_origin}" to "{target_origin}" '
            "to protect API credentials.",
            retryable=False,
        )


def _check_content_length(headers: Mapping[str, str], max_bytes: int) -> None:
    content_length = _parse_optional_int(headers.get("content-length"))
    if content_length is not None and content_length > max_bytes:
        raise NetworkError(
            f"Response Content-Length ({content_length} bytes) exceeded configured "
            f"max_response_bytes ({max_bytes} bytes).",
            retryable=False,
        )


class _NoRedirectHandler(HTTPRedirectHandler):
    """Prevents urllib from silently forwarding auth headers across origins."""

    def redirect_request(  # type: ignore[override]
        self, req: Request, fp: Any, code: int, msg: str, headers: Any, newurl: str
    ) -> None:
        return None


class UrllibTransport:
    """Zero-dependency synchronous HTTP transport powered by Python's stdlib urllib."""

    def __init__(self, config: Config) -> None:
        self._config = config
        if config.verify_ssl:
            ctx = ssl.create_default_context()
        else:
            ctx = ssl._create_unverified_context()
        self._opener = build_opener(
            HTTPHandler(),
            HTTPSHandler(context=ctx),
            _NoRedirectHandler(),
        )

    def _read_bounded(self, stream: Any) -> str:
        max_bytes = self._config.max_response_bytes
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = stream.read(65536)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise NetworkError(
                    f"Response body exceeded configured max_response_bytes ({max_bytes} bytes).",
                    retryable=False,
                )
            chunks.append(chunk)
        return b"".join(chunks).decode("utf-8", errors="replace")

    def send(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: Optional[bytes],
        timeout: float,
    ) -> RawResponse:
        current_url = url
        current_method = validate_method(method)
        current_body = body
        current_headers = dict(headers)
        _assert_same_origin(current_url, self._config.origin)

        for _ in range(MAX_REDIRECTS + 1):
            req = Request(
                current_url,
                data=current_body,
                headers=dict(current_headers),
                method=current_method,
            )
            try:
                with self._opener.open(req, timeout=timeout) as resp:
                    status = int(resp.getcode())
                    resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                    _check_content_length(resp_headers, self._config.max_response_bytes)
                    raw_text = self._read_bounded(resp)
                    return RawResponse(status_code=status, headers=resp_headers, body=raw_text)
            except HTTPError as exc:
                try:
                    status = int(exc.code)
                    resp_headers = (
                        {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
                    )
                    if status in REDIRECT_STATUS_CODES and "location" in resp_headers:
                        target = urljoin(current_url, resp_headers["location"])
                        _assert_same_origin(target, self._config.origin)
                        if status == 303 or (status in (301, 302) and current_method == "POST"):
                            current_method = "GET"
                            current_body = None
                            _delete_header_ci(current_headers, "Content-Type")
                        current_url = target
                        continue
                    _check_content_length(resp_headers, self._config.max_response_bytes)
                    raw_text = self._read_bounded(exc) if exc.fp is not None else ""
                    return RawResponse(status_code=status, headers=resp_headers, body=raw_text)
                finally:
                    exc.close()
            except socket.timeout as exc:
                raise TimeoutError(f"Request timed out after {timeout}s.", timeout=timeout) from exc
            except URLError as exc:
                if isinstance(exc.reason, socket.timeout):
                    raise TimeoutError(
                        f"Request timed out after {timeout}s.", timeout=timeout
                    ) from exc
                raise NetworkError(f"Network error: {exc.reason}") from exc
            except OSError as exc:
                raise NetworkError(f"Network error: {exc}") from exc

        raise NetworkError(f"Exceeded maximum redirects ({MAX_REDIRECTS}).", retryable=False)

    def close(self) -> None:
        return None


class HttpxAsyncTransport:
    """Optional asynchronous transport powered by `httpx` (`pip install fitment-api[async]`)."""

    def __init__(self, config: Config) -> None:
        try:
            import httpx
        except ImportError as exc:
            raise ConfigurationError(
                'AsyncFitmentClient requires "httpx". Install it with: pip install "fitment-api[async]"'
            ) from exc

        self._httpx = httpx
        self._config = config
        self._client = httpx.AsyncClient(
            verify=config.verify_ssl,
            follow_redirects=False,
        )

    async def send(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: Optional[bytes],
        timeout: float,
    ) -> RawResponse:
        current_url = url
        current_method = validate_method(method)
        current_body = body
        current_headers = dict(headers)
        _assert_same_origin(current_url, self._config.origin)

        for _ in range(MAX_REDIRECTS + 1):
            try:
                async with self._client.stream(
                    current_method,
                    current_url,
                    headers=dict(current_headers),
                    content=current_body,
                    timeout=timeout,
                ) as resp:
                    status = resp.status_code
                    resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                    if status in REDIRECT_STATUS_CODES and "location" in resp_headers:
                        target = urljoin(current_url, resp_headers["location"])
                        _assert_same_origin(target, self._config.origin)
                        if status == 303 or (status in (301, 302) and current_method == "POST"):
                            current_method = "GET"
                            current_body = None
                            _delete_header_ci(current_headers, "Content-Type")
                        current_url = target
                        continue

                    _check_content_length(resp_headers, self._config.max_response_bytes)
                    chunks: list[bytes] = []
                    total = 0
                    async for chunk in resp.aiter_bytes():
                        total += len(chunk)
                        if total > self._config.max_response_bytes:
                            raise NetworkError(
                                f"Response body exceeded configured max_response_bytes ({self._config.max_response_bytes} bytes).",
                                retryable=False,
                            )
                        chunks.append(chunk)

                    raw_text = b"".join(chunks).decode("utf-8", errors="replace")
                    return RawResponse(status_code=status, headers=resp_headers, body=raw_text)
            except self._httpx.TimeoutException as exc:
                raise TimeoutError(f"Request timed out after {timeout}s.", timeout=timeout) from exc
            except self._httpx.HTTPError as exc:
                raise NetworkError(f"Network error: {exc}") from exc

        raise NetworkError(f"Exceeded maximum redirects ({MAX_REDIRECTS}).", retryable=False)

    async def aclose(self) -> None:
        await self._client.aclose()
