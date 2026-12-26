"""Base service class shared by sync and async Fitment API clients."""

from __future__ import annotations

from typing import Any, Mapping, Optional, Union

from ..transport import encode_path_segment


class BaseService:
    """Base service that delegates HTTP calls to the owning FitmentClient."""

    prefix: str = ""

    def __init__(self, client: Any) -> None:
        self._client = client

    def _get(
        self,
        path: str,
        params: Optional[Mapping[str, Any]] = None,
        *,
        timeout: Optional[float] = None,
    ) -> Any:
        return self._client.request("GET", path, params=params, timeout=timeout)

    def _post(
        self,
        path: str,
        json_body: Optional[Any] = None,
        params: Optional[Mapping[str, Any]] = None,
        *,
        timeout: Optional[float] = None,
    ) -> Any:
        return self._client.request("POST", path, params=params, json_body=json_body, timeout=timeout)

    @staticmethod
    def _seg(value: Union[str, int], name: str) -> str:
        return encode_path_segment(value, name)
