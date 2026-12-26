"""Typed exception hierarchy for the Fitment API Python SDK."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Mapping, Optional, Union

from .models import RateLimit


class FitmentError(Exception):
    """Base exception for all Fitment API SDK errors."""


class ConfigurationError(FitmentError, ValueError):
    """Raised when SDK configuration or caller arguments are invalid or unsafe."""


class NetworkError(FitmentError):
    """Raised when a transport or network failure occurs before a valid HTTP response."""

    def __init__(self, message: str, *, retryable: bool = True) -> None:
        super().__init__(message)
        self.retryable = retryable


class TimeoutError(NetworkError):
    """Raised when a request exceeds the configured timeout."""

    def __init__(self, message: str, timeout: float) -> None:
        super().__init__(message, retryable=True)
        self.timeout = timeout


class FitmentApiError(FitmentError):
    """Base exception for non-2xx HTTP responses returned by Fitment API."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int,
        error_type: Optional[str] = None,
        parameter: Optional[str] = None,
        raw_body: str = "",
        data: Optional[Dict[str, Any]] = None,
        headers: Optional[Mapping[str, str]] = None,
        rate_limit: Optional[RateLimit] = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.error_type = error_type
        self.parameter = parameter
        self.raw_body = raw_body
        self.data: Dict[str, Any] = data or {}
        self.headers: Dict[str, str] = dict(headers) if headers else {}
        self.rate_limit = rate_limit


class AuthenticationError(FitmentApiError):
    """Raised on HTTP 401 (Unauthorized) or 403 (Forbidden)."""


class NotFoundError(FitmentApiError):
    """Raised on HTTP 404 (Not Found)."""


class ValidationError(FitmentApiError):
    """Raised on HTTP 400 (Bad Request) or 422 (Unprocessable Entity)."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int,
        error_type: Optional[str] = None,
        parameter: Optional[str] = None,
        raw_body: str = "",
        data: Optional[Dict[str, Any]] = None,
        headers: Optional[Mapping[str, str]] = None,
        rate_limit: Optional[RateLimit] = None,
        errors: Optional[Union[Dict[str, Any], list[Any]]] = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            error_type=error_type,
            parameter=parameter,
            raw_body=raw_body,
            data=data,
            headers=headers,
            rate_limit=rate_limit,
        )
        self.errors: Union[Dict[str, Any], list[Any]] = errors if errors is not None else []


class RateLimitExceededError(FitmentApiError):
    """Raised on HTTP 429 (Too Many Requests)."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int,
        error_type: Optional[str] = None,
        parameter: Optional[str] = None,
        raw_body: str = "",
        data: Optional[Dict[str, Any]] = None,
        headers: Optional[Mapping[str, str]] = None,
        rate_limit: Optional[RateLimit] = None,
        retry_after_seconds: Optional[int] = None,
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            error_type=error_type,
            parameter=parameter,
            raw_body=raw_body,
            data=data,
            headers=headers,
            rate_limit=rate_limit,
        )
        self.limit: Optional[int] = rate_limit.limit if rate_limit else None
        self.remaining: Optional[int] = rate_limit.remaining if rate_limit else None
        self.reset_timestamp: Optional[int] = rate_limit.reset_timestamp if rate_limit else None
        self.reset_at: Optional[datetime] = rate_limit.reset_at if rate_limit else None
        self.retry_after_seconds = retry_after_seconds
        self.is_demo: bool = rate_limit.is_demo if rate_limit else False


class ServerError(FitmentApiError):
    """Raised on HTTP 5xx server errors."""
