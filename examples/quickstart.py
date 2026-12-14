"""Quickstart example using Fitment API free demo mode."""

from fitment_api import FitmentClient

# Free demo mode — no registration required.
# For production API keys & pricing plans:
# https://fitment-api.com/en?utm_source=github&utm_medium=sdk_python&utm_campaign=fitment_sdk&utm_content=example_quickstart#pricing
with FitmentClient.demo() as client:
    # 1. Inspect active key & remaining quota
    me = client.me()
    print("Account:", me.data)
    print("Rate limit:", me.rate_limit)

    # 2. Fetch car tire brands
    brands = client.tires.brands(limit=5)
    print("Car tire brands:", brands.get("items", []))

    # 3. Reverse lookup by tire size
    by_size = client.tires.search_by_tire_size(size="205/55R16", limit=3)
    print("Vehicles for 205/55R16:", by_size.get("items", []))

    # 4. Automotive lamps by ECE code
    lamps = client.lamps.search_by_lamp(ece_code="H7", limit=3)
    print("H7 lamp vehicles:", lamps.get("items", []))
