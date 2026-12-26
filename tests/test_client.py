"""Security, reliability, retry, error-mapping, and async tests for Fitment API Python SDK."""

from __future__ import annotations

import asyncio
import json
import unittest
from typing import Any, Callable, Dict, List, Mapping, Optional
from urllib.parse import parse_qs, urlparse

from fitment_api import (
    AsyncFitmentClient,
    AuthenticationError,
    Config,
    ConfigurationError,
    FitmentClient,
    NetworkError,
    NotFoundError,
    RateLimitExceededError,
    RawResponse,
    ServerError,
    ValidationError,
)


class MockSyncTransport:
    def __init__(
        self,
        handler: Callable[[str, str, Mapping[str, str], Optional[bytes], float], RawResponse],
    ) -> None:
        self._handler = handler
        self.calls: List[Dict[str, Any]] = []

    def send(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: Optional[bytes],
        timeout: float,
    ) -> RawResponse:
        self.calls.append({"method": method, "url": url, "headers": dict(headers), "body": body})
        return self._handler(method, url, headers, body, timeout)

    def close(self) -> None:
        return None


class MockAsyncTransport:
    def __init__(
        self,
        handler: Callable[[str, str, Mapping[str, str], Optional[bytes], float], RawResponse],
    ) -> None:
        self._handler = handler
        self.calls: List[Dict[str, Any]] = []

    async def send(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: Optional[bytes],
        timeout: float,
    ) -> RawResponse:
        self.calls.append({"method": method, "url": url, "headers": dict(headers), "body": body})
        return self._handler(method, url, headers, body, timeout)

    async def aclose(self) -> None:
        return None


def json_raw(body: Any, status: int = 200, headers: Optional[Dict[str, str]] = None) -> RawResponse:
    merged = {"content-type": "application/json"}
    if headers:
        merged.update({k.lower(): v for k, v in headers.items()})
    return RawResponse(status_code=status, headers=merged, body=json.dumps(body))


class TestConfigAndSecurity(unittest.TestCase):
    def test_blocks_insecure_http_for_non_localhost(self) -> None:
        with self.assertRaises(ConfigurationError):
            Config(base_url="http://api.example.com")

    def test_allows_localhost_http_and_explicit_opt_in(self) -> None:
        cfg_local = Config(base_url="http://localhost:8080/api")
        self.assertEqual(cfg_local.base_url, "http://localhost:8080/api")

        cfg_opt = Config(base_url="http://internal.local", allow_insecure_http=True)
        self.assertEqual(cfg_opt.base_url, "http://internal.local")

    def test_rejects_embedded_credentials_and_query_in_base_url(self) -> None:
        with self.assertRaises(ConfigurationError):
            Config(base_url="https://user:pass@api.fitment-api.com")
        with self.assertRaises(ConfigurationError):
            Config(base_url="https://api.fitment-api.com?token=abc")

    def test_rejects_crlf_injection_in_api_key_and_headers(self) -> None:
        with self.assertRaises(ConfigurationError):
            Config(api_key="fit_live_123\r\nX-Injected: 1")
        with self.assertRaises(ConfigurationError):
            Config(headers={"X-Custom": "ok\nEvil: 1"})
        with self.assertRaises(ConfigurationError):
            Config(headers={"Invalid Header": "value"})

    def test_redacts_api_key_in_repr_and_to_dict(self) -> None:
        secret = "fit_live_super_secret_98765"
        client = FitmentClient(secret)
        self.assertNotIn(secret, repr(client))
        self.assertNotIn(secret, repr(client.config))
        self.assertEqual(client.config.to_dict()["api_key"], "[REDACTED]")

    def test_rejects_path_traversal_segments(self) -> None:
        transport = MockSyncTransport(lambda *_: json_raw({"ok": True}))
        client = FitmentClient("fit_test", transport=transport)
        with self.assertRaises(ConfigurationError):
            client.tires.models("..")
        with self.assertRaises(ConfigurationError):
            client.tires.models("1/../../me")
        self.assertEqual(len(transport.calls), 0)

    def test_header_only_auth_methods(self) -> None:
        transport = MockSyncTransport(lambda *_: json_raw({"ok": True}))
        c1 = FitmentClient("k1", auth_method="bearer", transport=transport)
        c2 = FitmentClient("k2", auth_method="x-api-token", transport=transport)
        c3 = FitmentClient("k3", auth_method="x-api-key", transport=transport)

        c1.me()
        c2.me()
        c3.me()

        self.assertNotIn("k1", transport.calls[0]["url"])
        self.assertEqual(transport.calls[0]["headers"]["Authorization"], "Bearer k1")
        self.assertEqual(transport.calls[1]["headers"]["X-Api-Token"], "k2")
        self.assertEqual(transport.calls[2]["headers"]["X-Api-Key"], "k3")

    def test_rejects_per_request_header_injection_and_auth_override(self) -> None:
        transport = MockSyncTransport(lambda *_: json_raw({"ok": True}))
        client = FitmentClient("fit_secret", transport=transport)

        with self.assertRaises(ConfigurationError):
            client.request("GET", "/v1/me", headers={"X-Test": "ok\r\nEvil: 1"})
        with self.assertRaises(ConfigurationError):
            client.request("GET", "/v1/me", headers={"Bad Header": "1"})

        # Lowercase authorization header must not duplicate or override configured API key
        client.request("GET", "/v1/me", headers={"authorization": "Bearer spoofed"})
        sent_headers = transport.calls[0]["headers"]
        auth_keys = [k for k in sent_headers if k.lower() == "authorization"]
        self.assertEqual(auth_keys, ["Authorization"])
        self.assertEqual(sent_headers["Authorization"], "Bearer fit_secret")

    def test_rejects_invalid_timeout_method_and_request_path(self) -> None:
        with self.assertRaises(ConfigurationError):
            Config(timeout=True)  # type: ignore[arg-type]
        with self.assertRaises(ConfigurationError):
            Config(timeout=float("nan"))
        with self.assertRaises(ConfigurationError):
            Config(timeout=float("inf"))

        transport = MockSyncTransport(lambda *_: json_raw({"ok": True}))
        client = FitmentClient("fit_test", transport=transport)

        with self.assertRaises(ConfigurationError):
            client.request("GET", "/v1/me", timeout=float("nan"))
        with self.assertRaises(ConfigurationError):
            client.request("GET\r\n", "/v1/me")
        with self.assertRaises(ConfigurationError):
            client.request("GET", "/v1/batteries/../../admin")
        with self.assertRaises(ConfigurationError):
            client.request("GET", "/v1/me#fragment")
        with self.assertRaises(ConfigurationError):
            client.tires.models(True)  # type: ignore[arg-type]
        self.assertEqual(len(transport.calls), 0)


class TestReliabilityAndErrors(unittest.TestCase):
    def test_retries_on_503_and_parses_rate_limit(self) -> None:
        attempts = {"count": 0}

        def handler(*_: Any) -> RawResponse:
            attempts["count"] += 1
            if attempts["count"] < 3:
                return json_raw({"error": "Service unavailable"}, status=503)
            return json_raw(
                {"items": [{"id": 1, "name": "BMW"}]},
                status=200,
                headers={
                    "X-RateLimit-Limit": "100",
                    "X-RateLimit-Remaining": "98",
                    "X-RateLimit-Reset": "1700000000",
                    "X-Cache": "HIT",
                },
            )

        transport = MockSyncTransport(handler)
        client = FitmentClient("fit_test", retry_attempts=2, retry_delay_ms=1, transport=transport)
        resp = client.tires.brands()

        self.assertEqual(attempts["count"], 3)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp["items"][0]["name"], "BMW")
        self.assertEqual(resp.rate_limit.limit, 100)
        self.assertEqual(resp.rate_limit.remaining, 98)
        self.assertEqual(resp.rate_limit.cache_status, "HIT")
        self.assertIsNotNone(client.last_rate_limit)

    def test_retries_on_network_error(self) -> None:
        attempts = {"count": 0}

        def handler(*_: Any) -> RawResponse:
            attempts["count"] += 1
            if attempts["count"] == 1:
                raise NetworkError("Connection reset")
            return json_raw({"ok": True})

        transport = MockSyncTransport(handler)
        client = FitmentClient("fit_test", retry_attempts=2, retry_delay_ms=1, transport=transport)
        resp = client.me()
        self.assertEqual(attempts["count"], 2)
        self.assertTrue(resp["ok"])

    def test_does_not_retry_non_retryable_network_error(self) -> None:
        attempts = {"count": 0}

        def handler(*_: Any) -> RawResponse:
            attempts["count"] += 1
            raise NetworkError("Cross-origin redirect refused", retryable=False)

        transport = MockSyncTransport(handler)
        client = FitmentClient("fit_test", retry_attempts=2, retry_delay_ms=1, transport=transport)
        with self.assertRaises(NetworkError):
            client.me()
        self.assertEqual(attempts["count"], 1)

    def test_error_mapping_and_non_retryable_statuses(self) -> None:
        cases = [
            (
                401,
                {"error": {"code": 401, "type": "UNAUTHORIZED", "message": "Bad key"}},
                {},
                AuthenticationError,
                "UNAUTHORIZED",
                1,
            ),
            (
                404,
                {"error": {"code": 404, "type": "NOT_FOUND", "message": "Missing"}},
                {},
                NotFoundError,
                "NOT_FOUND",
                1,
            ),
            (
                400,
                {
                    "error": {
                        "code": 400,
                        "type": "INVALID_PARAMETER",
                        "message": "Bad",
                        "parameter": "brand_id",
                        "errors": {"q": ["err"]},
                    }
                },
                {},
                ValidationError,
                "INVALID_PARAMETER",
                1,
            ),
            (
                429,
                {"error": {"code": 429, "type": "RATE_LIMIT_EXCEEDED", "message": "Too many"}},
                {"Retry-After": "0"},
                RateLimitExceededError,
                "RATE_LIMIT_EXCEEDED",
                3,
            ),
            (
                500,
                {"error": {"code": 500, "type": "INTERNAL_ERROR", "message": "Crash"}},
                {},
                ServerError,
                "INTERNAL_ERROR",
                1,
            ),
        ]
        for status, body, headers, exc_cls, expected_type, expected_calls in cases:
            transport = MockSyncTransport(
                lambda *_a, s=status, b=body, h=headers: json_raw(b, status=s, headers=h)
            )
            client = FitmentClient(
                "fit_test", retry_attempts=2, retry_delay_ms=1, transport=transport
            )
            with self.assertRaises(exc_cls) as ctx:
                client.me()
            self.assertEqual(ctx.exception.error_type, expected_type)
            self.assertEqual(len(transport.calls), expected_calls)

    def test_sync_pagination(self) -> None:
        def handler(_m: str, url: str, *_rest: Any) -> RawResponse:
            page = int(parse_qs(urlparse(url).query).get("page", ["1"])[0])
            return json_raw(
                {
                    "items": [{"id": page * 10 + 1}, {"id": page * 10 + 2}],
                    "meta": {"page": page, "pages": 3, "total": 6, "limit": 2},
                }
            )

        transport = MockSyncTransport(handler)
        with FitmentClient.demo(transport=transport) as client:
            items = list(client.paginate(lambda p: client.tires.brands(page=p, limit=2)))

        self.assertEqual([i["id"] for i in items], [11, 12, 21, 22, 31, 32])
        self.assertEqual(len(transport.calls), 3)

    def test_sync_pagination_with_top_level_total_pages(self) -> None:
        def handler(_m: str, url: str, *_rest: Any) -> RawResponse:
            page = int(parse_qs(urlparse(url).query).get("page", ["1"])[0])
            return json_raw(
                {
                    "page": page,
                    "limit": 2,
                    "total_items": 4,
                    "total_pages": 2,
                    "items": [{"id": page * 10 + 1}, {"id": page * 10 + 2}],
                }
            )

        transport = MockSyncTransport(handler)
        with FitmentClient.demo(transport=transport) as client:
            items = list(client.paginate(lambda p: client.batteries.car.brands(page=p, limit=2)))

        self.assertEqual([i["id"] for i in items], [11, 12, 21, 22])
        self.assertEqual(len(transport.calls), 2)

    def test_async_client_and_pagination(self) -> None:
        def handler(_m: str, url: str, *_rest: Any) -> RawResponse:
            page = int(parse_qs(urlparse(url).query).get("page", ["1"])[0])
            return json_raw(
                {
                    "items": [{"id": page}],
                    "meta": {"page": page, "pages": 2, "total": 2, "limit": 1},
                }
            )

        async def run() -> List[int]:
            transport = MockAsyncTransport(handler)
            async with AsyncFitmentClient.demo(transport=transport) as client:
                collected: List[int] = []
                async for item in client.paginate(lambda p: client.tires.brands(page=p, limit=1)):
                    collected.append(item["id"])
                return collected

        result = asyncio.run(run())
        self.assertEqual(result, [1, 2])


if __name__ == "__main__":
    unittest.main()
