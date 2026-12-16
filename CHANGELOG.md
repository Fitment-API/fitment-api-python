# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0] - 2026-12-16

### Removed
- Removed `ImagesService` (`client.images`, `MAX_BATCH_ITEMS`) and `CoverageService` (`client.coverage`) to match the updated Fitment API v1 OpenAPI specification.

### Added
- Exposed `error_type` on `FitmentApiError` (and subclasses) parsed from `error.type` in API error payloads (e.g., `INVALID_PARAMETER`, `DEMO_LIMITATION`, `RATE_LIMIT_EXCEEDED`).

### Security
- Prevented retries on non-retryable security/policy `NetworkError` exceptions (cross-origin redirect refusals, control characters in URLs, max redirects exceeded, and `max_response_bytes` violations) via `NetworkError.retryable`.
- Added early `Content-Length` bounds validation against `max_response_bytes` before reading response streams.

## [1.1.0] - 2026-12-14

### Added
- **Batteries API update:**
  - Switched primary car transport type from `cars` to `car` (`BATTERY_TRANSPORT_TYPES = ("car", "moto", "truck", "boat")` and `client.batteries.car`), while keeping `client.batteries.cars` and `"cars"` as backwards-compatible aliases that normalize to `"car"`.
  - Added reverse-lookup endpoint `search_by_battery()` / `by_battery()` (`GET /v1/batteries/{type}/by-battery`) on both `BatteriesService` and `BatteryCategoryService`.
  - Added new filter parameters: `year` on `brands()`, `model_group` and `year` on `models()`, `q`, `year`, `fuel_type`, and `body_type` on `modifications()`, and `role` and `technology` on `modification()`.
  - Exported `BATTERY_ROLES` and `BATTERY_POLARITIES` constants.
- **Security & reliability hardening:**
  - Validated per-request `headers` in `client.request()` against CRLF/NUL injection and invalid header names, with case-insensitive header deduplication so auth headers cannot be duplicated or overridden.
  - Validated `timeout` against `bool`, `NaN`, and `Infinity` in both `Config` and per-request `client.request()`.
  - Validated HTTP `method`, request `path` (blocking `..` traversal, fragments, backslashes, and control characters), query parameter names, and `encode_path_segment` (rejecting `None`/`bool`).
  - Hardened redirect handling: reject control characters in `Location`, enforce same-origin checks before sending, convert `301`/`302` `POST` redirects to `GET` without `Content-Type`/body, and always close `HTTPError` streams in `UrllibTransport` to prevent socket leaks.
  - Updated `paginate()` stop detection to support top-level `total_pages` and `total_items` fields returned by Fitment API.

## [1.0.0] - 2026-12-14

### Added
- Initial release of the official Fitment API Python SDK (`Python 3.9+`, PEP 561 typed).
- Zero-dependency synchronous `FitmentClient` (`urllib` + strict TLS) and optional `AsyncFitmentClient` (`httpx` via `fitment-api[async]`).
- Full coverage of Fitment API v1 services: Tires & Wheels, Motorcycle Tires, Windshield Wipers, Batteries (`cars`, `moto`, `truck`, `boat`), Automotive Lamps, Product Images (including `POST /v1/images/batch`), Public Coverage, Account Introspection (`/v1/me`), Stats, and Discovery.
- Security controls: HTTPS enforcement, header-only auth (`bearer`, `x-api-token`, `x-api-key`), cross-origin redirect blocking, API key redaction, CRLF header injection prevention, path segment validation, and bounded response reading.
- Reliability features: strict timeouts, exponential backoff with jitter and `Retry-After` handling, typed exception hierarchy, rate-limit metadata parsing, and sync/async auto-pagination.
