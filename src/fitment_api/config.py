"""Validated, security-hardened configuration for FitmentClient."""

from __future__ import annotations

import math
import re
from typing import Any, Dict, Mapping, Optional
from urllib.parse import urlparse

from .errors import ConfigurationError
from .version import __version__

DEFAULT_BASE_URL = "https://api.fitment-api.com"
DEMO_KEY = "fitment_demo_key"

AUTH_METHOD_BEARER = "bearer"
AUTH_METHOD_X_API_TOKEN = "x-api-token"
AUTH_METHOD_X_API_KEY = "x-api-key"

SUPPORTED_AUTH_METHODS = frozenset(
    {AUTH_METHOD_BEARER, AUTH_METHOD_X_API_TOKEN, AUTH_METHOD_X_API_KEY}
)
LOCALHOST_HOSTNAMES = frozenset({"localhost", "127.0.0.1", "::1", "[::1]"})

_CONTROL_CHARS = re.compile(r"[\r\n\x00]")
_HEADER_NAME_RE = re.compile(r"^[!#$%&'*+\-.^_`|~0-9A-Za-z]+$")


def _assert_no_control_chars(value: str, field_name: str) -> None:
    if _CONTROL_CHARS.search(value):
        raise ConfigurationError(
            f"{field_name} must not contain CR, LF, or NUL control characters."
        )


def validate_timeout(timeout: Any) -> float:
    """Validate request timeout (finite float between 0.1 and 300.0 seconds)."""
    if (
        isinstance(timeout, bool)
        or not isinstance(timeout, (int, float))
        or not math.isfinite(timeout)
        or timeout < 0.1
        or timeout > 300.0
    ):
        raise ConfigurationError("timeout must be a finite number between 0.1 and 300.0 seconds.")
    return float(timeout)


def validate_header_map(headers: Mapping[str, str]) -> Dict[str, str]:
    """Validate custom HTTP headers against CRLF/NUL injection and invalid names."""
    validated: Dict[str, str] = {}
    for name, value in headers.items():
        if not isinstance(name, str) or not _HEADER_NAME_RE.match(name):
            raise ConfigurationError(f'Invalid HTTP header name "{name}".')
        text_value = str(value)
        _assert_no_control_chars(text_value, f'header "{name}"')
        validated[name] = text_value
    return validated


def _validate_base_url(raw_url: str, allow_insecure_http: bool) -> tuple[str, str]:
    trimmed = raw_url.strip()
    if not trimmed:
        trimmed = DEFAULT_BASE_URL

    parsed = urlparse(trimmed)
    if parsed.scheme not in ("https", "http") or not parsed.netloc:
        raise ConfigurationError(
            f'Invalid base_url "{trimmed}". Must be an absolute https:// URL (or http:// for localhost).'
        )

    if parsed.username is not None or parsed.password is not None:
        raise ConfigurationError("base_url must not contain embedded credentials.")

    if parsed.query or parsed.fragment:
        raise ConfigurationError("base_url must not contain query parameters or fragments.")

    hostname = (parsed.hostname or "").lower()
    if parsed.scheme == "http" and not allow_insecure_http and hostname not in LOCALHOST_HOSTNAMES:
        raise ConfigurationError(
            "Insecure http:// base_url is blocked by default for non-localhost hosts to protect your API key. "
            "Use https:// or explicitly set allow_insecure_http=True."
        )

    origin = f"{parsed.scheme}://{parsed.netloc.lower()}"
    return trimmed.rstrip("/"), origin


class Config:
    """Immutable-style validated runtime configuration for Fitment API clients.

    API keys are intentionally redacted in ``repr()`` and ``to_dict()``.
    """

    DEFAULT_BASE_URL = DEFAULT_BASE_URL
    DEMO_KEY = DEMO_KEY

    def __init__(
        self,
        *,
        api_key: Optional[str] = None,
        token: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        allow_insecure_http: bool = False,
        auth_method: str = AUTH_METHOD_BEARER,
        timeout: float = 30.0,
        retry_attempts: int = 2,
        retry_delay_ms: int = 500,
        max_response_bytes: int = 10 * 1024 * 1024,
        verify_ssl: bool = True,
        headers: Optional[Mapping[str, str]] = None,
    ) -> None:
        raw_key = api_key if api_key is not None else token
        if raw_key is not None:
            if not isinstance(raw_key, str):
                raise ConfigurationError("api_key must be a string or None.")
            cleaned_key = raw_key.strip()
            _assert_no_control_chars(cleaned_key, "api_key")
            self._api_key: Optional[str] = cleaned_key or None
        else:
            self._api_key = None

        self.base_url, self.origin = _validate_base_url(base_url, allow_insecure_http)

        normalized_auth = auth_method.strip().lower()
        if normalized_auth not in SUPPORTED_AUTH_METHODS:
            raise ConfigurationError(
                f'Invalid auth_method "{auth_method}". Supported: "bearer", "x-api-token", "x-api-key".'
            )
        self.auth_method = normalized_auth

        self.timeout = validate_timeout(timeout)

        if not isinstance(retry_attempts, int) or isinstance(retry_attempts, bool) or not (0 <= retry_attempts <= 5):
            raise ConfigurationError("retry_attempts must be an integer between 0 and 5.")
        self.retry_attempts = retry_attempts

        if not isinstance(retry_delay_ms, int) or isinstance(retry_delay_ms, bool) or not (0 <= retry_delay_ms <= 30_000):
            raise ConfigurationError("retry_delay_ms must be an integer between 0 and 30000.")
        self.retry_delay_ms = retry_delay_ms

        if (
            not isinstance(max_response_bytes, int)
            or isinstance(max_response_bytes, bool)
            or not (1024 <= max_response_bytes <= 100 * 1024 * 1024)
        ):
            raise ConfigurationError(
                "max_response_bytes must be an integer between 1024 and 104857600."
            )
        self.max_response_bytes = max_response_bytes
        self.verify_ssl = bool(verify_ssl)

        merged_headers: Dict[str, str] = {
            "Accept": "application/json",
            "User-Agent": f"Fitment-Python-SDK/{__version__} (+https://fitment-api.com)",
        }
        if headers:
            validated = validate_header_map(headers)
            for name, value in validated.items():
                existing = [k for k in merged_headers if k.lower() == name.lower()]
                for key in existing:
                    del merged_headers[key]
                merged_headers[name] = value
        self.default_headers: Dict[str, str] = merged_headers

    @classmethod
    def demo(cls, **kwargs: Any) -> "Config":
        """Create a preconfigured demo Config using the public demo API key."""
        kwargs.pop("api_key", None)
        kwargs.pop("token", None)
        return cls(api_key=DEMO_KEY, **kwargs)

    @property
    def api_key(self) -> Optional[str]:
        return self._api_key

    def to_dict(self) -> Dict[str, Any]:
        """Return a safe dictionary representation with the API key redacted."""
        return {
            "base_url": self.base_url,
            "auth_method": self.auth_method,
            "api_key": "[REDACTED]" if self._api_key else None,
            "timeout": self.timeout,
            "retry_attempts": self.retry_attempts,
            "retry_delay_ms": self.retry_delay_ms,
            "max_response_bytes": self.max_response_bytes,
            "verify_ssl": self.verify_ssl,
        }

    def __repr__(self) -> str:
        return (
            f"Config(base_url={self.base_url!r}, auth_method={self.auth_method!r}, "
            f"api_key={'[REDACTED]' if self._api_key else None!r}, timeout={self.timeout!r})"
        )
