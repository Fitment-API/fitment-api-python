# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-26

### Added
- Official Fitment API Python SDK (`Python 3.9+`, PEP 561 typed) aligned with Fitment API OpenAPI 3.0.3 (`v1.1.0`).
- Zero-dependency synchronous `FitmentClient` (`urllib` + strict TLS) and optional `AsyncFitmentClient` (`httpx` via `fitment-api[async]`).
- Full coverage of all Fitment API modules:
  - **Tires & Wheels** (`/v1/tires`): brands, models, years, modifications, modification card with `include` section filtering, search, `by-size`, and `by-wheel-size`.
  - **Motorcycle Tires** (`/v1/moto-tires`): brands, models, modifications, modification card, search, and `by-size`.
  - **Windshield Wipers** (`/v1/wipers`): mounts, brands, models, modifications, modification card, and search.
  - **Batteries** (`/v1/batteries`): unified `vehicle_type` (`car`, `moto`, `truck`, `boat`) query parameter and scoped helpers (`client.batteries.car`, `.moto`, `.truck`, `.boat`), brands, models, modifications, modification card, search, and `by-battery` reverse lookup.
  - **Automotive Lamps** (`/v1/lamps`): unified `vehicle_type` (`car`, `truck`, `moto`) query parameter and scoped helpers (`client.lamps.car`, `.truck`, `.moto`), position groups, brands, models, modifications, modification card (`position_group_id`, `position_id`, `technology_id`, `ece_code`, `bulb_base`), search, and `by-lamp` reverse lookup.
  - **System**: `/`, `/openapi.json`, `/v1/me`, and `/v1/stats`.
- Security controls: HTTPS enforcement, header-only auth (`bearer`, `x-api-token`, `x-api-key`), cross-origin redirect blocking, API key redaction, CRLF/NUL header and method injection prevention, path traversal validation, early `Content-Length` checks, bounded response reading, and non-retryable policy errors.
- Reliability features: strict finite timeouts, exponential backoff with jitter and `Retry-After` handling, typed exception hierarchy with `error_type` and `parameter`, rate-limit metadata parsing, and sync/async auto-pagination.
