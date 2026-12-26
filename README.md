# Fitment API Python SDK

[![Python Version](https://img.shields.io/badge/python-%3E%3D3.9-3776AB.svg)](https://www.python.org)
[![Typed: PEP 561](https://img.shields.io/badge/typing-PEP%20561-blue.svg)](src/fitment_api/py.typed)
[![Zero Core Dependencies](https://img.shields.io/badge/core%20dependencies-0-brightgreen.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Official Python client library for **[Fitment API](https://fitment-api.com/en?utm_source=github&utm_medium=sdk_python&utm_campaign=fitment_sdk&utm_content=header_brand)** — unified automotive fitment data for **Python 3.9 – 3.13+**, with a zero-dependency synchronous client (`FitmentClient`) and an optional `asyncio` client (`AsyncFitmentClient` via `httpx`).

- **API Pricing & Production Keys:** [View Fitment API Plans & Pricing →](https://fitment-api.com/en?utm_source=github&utm_medium=sdk_python&utm_campaign=fitment_sdk&utm_content=top_pricing#pricing)
- **Developer Cabinet:** [Manage API Keys & Quotas →](https://fitment-api.com/en/cabinet?utm_source=github&utm_medium=sdk_python&utm_campaign=fitment_sdk&utm_content=top_cabinet)
- **Interactive API Reference (ReDoc):** [api.fitment-api.com/docs](https://api.fitment-api.com/docs)

---

## Supported Modules

| Module | Client Property | Description |
|---|---|---|
| **Tires & Wheels** | `client.tires` | Car tire/wheel fitment, PCD/DIA/ET specs, `include` section filtering & reverse lookup |
| **Motorcycle Tires** | `client.moto_tires` | Front & rear moto tire sizes (metric, inch, alpha, flotation) & reverse lookup |
| **Windshield Wipers** | `client.wipers` | Driver, passenger & rear blade lengths (mm & inches) and arm mount reference photos |
| **Batteries** | `client.batteries` | Unified `vehicle_type` (`car`, `moto`, `truck`, `boat`) & scoped helpers, Ah/CCA, AGM/EFB, polarity, DIN polarity & reverse lookup |
| **Automotive Lamps** | `client.lamps` | Unified `vehicle_type` (`car`, `truck`, `moto`) & scoped helpers, position groups, ECE codes, bulb bases & reverse lookup |
| **Account & Stats** | `client.me()`, `client.stats` | Live API key quota/permissions (`/v1/me`) and global catalog statistics (`/v1/stats`) |
| **Discovery** | `client.discovery` | API metadata (`/`) and OpenAPI 3.0.3 schema (`/openapi.json`) |

---

## Security & Reliability by Design

- **Zero Required Core Dependencies:** Synchronous `FitmentClient` runs on Python's standard library (`urllib` + strict `ssl.create_default_context()`), minimizing supply-chain risk and eliminating dependency conflicts.
- **Header-Only Authentication:** API keys are sent exclusively via HTTP headers (`Authorization: Bearer`, `X-Api-Token`, or `X-Api-Key`), never in query strings.
- **HTTPS Enforced by Default:** Plaintext `http://` base URLs are blocked for non-localhost hosts unless explicitly enabled (`allow_insecure_http=True`).
- **Cross-Origin Redirect Protection:** Automatic redirect following is disabled; only same-origin redirects are followed so credentials are never leaked to a third-party domain.
- **Automatic Secret Redaction:** API keys are replaced with `[REDACTED]` in `repr(client)`, `repr(config)`, and `config.to_dict()`.
- **Path Traversal & Header Injection Guards:** Validates path segments (`..`, `.`, slashes), request paths, HTTP methods, and rejects CR/LF/NUL characters in keys and headers.
- **Bounded Memory & Timeouts:** Strict finite `timeout` validation, early `Content-Length` rejection, and `max_response_bytes` cap (10 MB default).
- **Resilient Retries:** Exponential backoff with jitter and `Retry-After` handling for transient network failures, `429`, `502`, `503`, and `504` responses (never retries `400`, `401`, `403`, `404`, or security/policy rejections).

---

## Installation

### From PyPI

```bash
# Synchronous client (zero external dependencies)
pip install fitment-api

# With async support (AsyncFitmentClient via httpx)
pip install "fitment-api[async]"
```

### Directly from GitHub

```bash
pip install "git+https://github.com/bogdan281989/fitment-sdk-python.git"
```

---

## Quick Start

### 1. Free Demo Mode (No Registration Required)

```python
from fitment_api import FitmentClient

with FitmentClient.demo() as client:
    resp = client.tires.brands(limit=10)
    for brand in resp["items"]:
        print(brand["name"])

    print("Remaining demo quota:", resp.rate_limit.remaining)
```

### 2. Production Mode (Live API Key)

Get your production API key and compare plans on the **[Fitment API Pricing Page](https://fitment-api.com/en?utm_source=github&utm_medium=sdk_python&utm_campaign=fitment_sdk&utm_content=quickstart_pricing#pricing)**.

```python
import os
from fitment_api import FitmentClient

with FitmentClient(
    os.environ["FITMENT_API_KEY"],
    auth_method="bearer",     # "bearer" | "x-api-token" | "x-api-key"
    timeout=15.0,             # Request timeout in seconds (default: 30.0)
    retry_attempts=2,         # Retries on transient errors (default: 2, max: 5)
    retry_delay_ms=500,       # Base backoff delay (default: 500)
) as client:
    # Check key permissions & remaining daily quota
    me = client.me()
    print(me.data)
```

### 3. Asynchronous Mode (`asyncio` / FastAPI)

```python
import asyncio
import os
from fitment_api import AsyncFitmentClient

async def main() -> None:
    async with AsyncFitmentClient(os.environ["FITMENT_API_KEY"]) as client:
        brands = await client.tires.brands(q="BMW")
        print(brands["items"])

asyncio.run(main())
```

---

## Usage Examples

### Tires & Wheels

```python
brands = client.tires.brands(q="BMW")
models = client.tires.models(brand_id)
years = client.tires.years(model_id)
mods = client.tires.modifications(model_id, year=2023)

# Full fitment card or filtered sections (?include=tires / ?include=wheels)
card = client.tires.modification(modification_id)
tires_only = client.tires.modification(modification_id, include="tires")
wheels_only = client.tires.modification(modification_id, include="wheels")

# Reverse lookup by tire or wheel size
cars_by_tire = client.tires.search_by_tire_size(size="205/55R16", is_stock=True)
cars_by_wheel = client.tires.search_by_wheel_size(drilling="5x112", diameter=17)
```

### Motorcycle Tires

```python
moto_brands = client.moto_tires.brands(q="Aprilia")
moto_models = client.moto_tires.models(brand_id)
moto_mods = client.moto_tires.modifications(model_id, year=2025)
fitment = client.moto_tires.modification(modification_id)
by_size = client.moto_tires.search_by_size(size="120/70R17", axle="front")
```

### Windshield Wipers

```python
mounts = client.wipers.mounts()
brands = client.wipers.brands(q="Audi")
models = client.wipers.models(brand_id)
mods = client.wipers.modifications(model_id)
card = client.wipers.modification(modification_id)
results = client.wipers.search(brand="Toyota", mount_type="Hook")
```

### Batteries (`car`, `moto`, `truck`, `boat`)

```python
# Scoped helpers (pass ?vehicle_type=car|moto|truck|boat automatically)
car_brands = client.batteries.car.brands(q="BMW", year=2020)
car_models = client.batteries.car.models(brand_id, model_group="3 Series", year=2020)
car_mods = client.batteries.car.modifications(model_id, fuel_type="Diesel", year=2020)
car_card = client.batteries.car.modification(modification_id, role="start_stop", technology="AGM")

# Reverse lookup: find vehicles compatible with specific battery specs
vehicles_by_battery = client.batteries.car.search_by_battery(
    capacity_ah=80,
    technology="AGM",
    polarity="right",
    din_polarity="0",
    case_size="H7/LN4",
    coding_required=True,
)

# Direct calls with optional vehicle_type
moto_bats = client.batteries.search(vehicle_type="moto", capacity_ah=12, polarity="left")
truck_models = client.batteries.truck.models(brand_id)
boat_card = client.batteries.boat.modification(modification_id)
```

### Automotive Lamps (`car`, `truck`, `moto`)

```python
positions = client.lamps.positions(q="Low beam")
car_brands = client.lamps.car.brands(q="Audi")
car_models = client.lamps.car.models(brand_id)
car_mods = client.lamps.modifications(model_id, year=2012)
car_lamps = client.lamps.modification(
    modification_id,
    position_group_id=1,
    ece_code="H7",
    bulb_base="PX26d",
)
vehicles_by_lamp = client.lamps.car.search_by_lamp(ece_code="H7", bulb_base="PX26d", year=2012)
```

### Auto-Pagination

```python
for brand in client.paginate(
    lambda page: client.tires.brands(page=page, limit=50),
    max_pages=10,
):
    print(brand["name"])
```

---

## Error Handling

```python
from fitment_api import (
    AuthenticationError,
    FitmentError,
    NotFoundError,
    RateLimitExceededError,
    TimeoutError,
    ValidationError,
)

try:
    client.tires.modification(999999)
except RateLimitExceededError as exc:
    print(f"Quota exceeded ({exc.error_type}). Resets at: {exc.reset_at}")
except AuthenticationError as exc:
    print(f"Auth error ({exc.error_type}): {exc}")
except NotFoundError:
    print("Resource not found.")
except ValidationError as exc:
    print(f"Invalid parameter ({exc.parameter}): {exc}")
except TimeoutError as exc:
    print(f"Request timed out after {exc.timeout}s.")
except FitmentError as exc:
    print("Fitment SDK error:", exc)
```

---

## Pricing & API Access

Start for free with `FitmentClient.demo()` (100 req/hour, demo brands), then upgrade when you need full catalog access and production rate limits:

- **[Compare API Pricing Plans (Monthly & Annual -20%)](https://fitment-api.com/en?utm_source=github&utm_medium=sdk_python&utm_campaign=fitment_sdk&utm_content=footer_pricing#pricing)**
- **[Standalone SQL / CSV Database Dumps](https://fitment-api.com/en/dumps?utm_source=github&utm_medium=sdk_python&utm_campaign=fitment_sdk&utm_content=footer_dumps)**
- **[Create an Account & Get Your API Key](https://fitment-api.com/en/cabinet?utm_source=github&utm_medium=sdk_python&utm_campaign=fitment_sdk&utm_content=footer_cabinet)**

---

## Development

```bash
pip install -e ".[dev]"
pytest
mypy src
ruff check src tests
```

## Security

See [SECURITY.md](SECURITY.md) for security guarantees and vulnerability disclosure guidelines.

## License

MIT — see [LICENSE](LICENSE).
