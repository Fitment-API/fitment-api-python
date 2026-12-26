"""Service endpoint and parameter verification tests for Fitment API Python SDK."""

from __future__ import annotations

import json
import unittest
from typing import Any, Dict, List, Mapping, Optional

from fitment_api import ConfigurationError, FitmentClient, RawResponse


class RecordingTransport:
    def __init__(self) -> None:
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
        return RawResponse(
            status_code=200,
            headers={"content-type": "application/json"},
            body=json.dumps({"ok": True, "items": []}),
        )

    def close(self) -> None:
        return None


class TestAllServices(unittest.TestCase):
    def setUp(self) -> None:
        self.transport = RecordingTransport()
        self.client = FitmentClient.demo(transport=self.transport, retry_attempts=0)

    def _urls(self) -> List[str]:
        return [c["url"] for c in self.transport.calls]

    def test_tires_service(self) -> None:
        self.client.tires.brands(q="BMW", page=2, limit=25)
        self.client.tires.models(12)
        self.client.tires.years(34)
        self.client.tires.modifications(34, year=2022, q="TDI")
        self.client.tires.modification(567)
        self.client.tires.modification(567, include="tires")
        self.client.tires.modification(567, include=["tires", "wheels"])
        self.client.tires.search(brand="Audi", pcd="112", bolt_count=5)
        self.client.tires.search_by_tire_size(size="205/55R16", is_stock=True)
        self.client.tires.search_by_wheel_size(drilling="5x112", diameter=17)

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/v1/tires/brands?q=BMW&page=2&limit=25",
                "https://api.fitment-api.com/v1/tires/brands/12/models",
                "https://api.fitment-api.com/v1/tires/models/34/years",
                "https://api.fitment-api.com/v1/tires/models/34/modifications?year=2022&q=TDI",
                "https://api.fitment-api.com/v1/tires/modifications/567",
                "https://api.fitment-api.com/v1/tires/modifications/567?include=tires",
                "https://api.fitment-api.com/v1/tires/modifications/567?include=tires%2Cwheels",
                "https://api.fitment-api.com/v1/tires/search?brand=Audi&pcd=112&bolt_count=5",
                "https://api.fitment-api.com/v1/tires/by-size?size=205%2F55R16&is_stock=1",
                "https://api.fitment-api.com/v1/tires/by-wheel-size?drilling=5x112&diameter=17",
            ],
        )

    def test_moto_tires_service(self) -> None:
        self.client.moto_tires.brands(q="Yamaha")
        self.client.moto_tires.models(1, q="MT")
        self.client.moto_tires.modifications(10, year=2025)
        self.client.moto_tires.modification(509)
        self.client.moto_tires.search(brand="Aprilia", year=2025)
        self.client.moto_tires.search_by_size(size="120/70R17", axle="front")

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/v1/moto-tires/brands?q=Yamaha",
                "https://api.fitment-api.com/v1/moto-tires/brands/1/models?q=MT",
                "https://api.fitment-api.com/v1/moto-tires/models/10/modifications?year=2025",
                "https://api.fitment-api.com/v1/moto-tires/modifications/509",
                "https://api.fitment-api.com/v1/moto-tires/search?brand=Aprilia&year=2025",
                "https://api.fitment-api.com/v1/moto-tires/by-size?size=120%2F70R17&axle=front",
            ],
        )

    def test_wipers_service(self) -> None:
        self.client.wipers.mounts()
        self.client.wipers.brands(q="Audi")
        self.client.wipers.models(1, q="A4")
        self.client.wipers.modifications(12)
        self.client.wipers.modification(501)
        self.client.wipers.search(brand="Toyota", mount_type="Hook")

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/v1/wipers/mounts",
                "https://api.fitment-api.com/v1/wipers/brands?q=Audi",
                "https://api.fitment-api.com/v1/wipers/brands/1/models?q=A4",
                "https://api.fitment-api.com/v1/wipers/models/12/modifications",
                "https://api.fitment-api.com/v1/wipers/modifications/501",
                "https://api.fitment-api.com/v1/wipers/search?brand=Toyota&mount_type=Hook",
            ],
        )

    def test_batteries_service_and_validation(self) -> None:
        self.client.batteries.brands(vehicle_type="car", q="BMW", year=2020)
        self.client.batteries.car.models(7, model_group="3 Series", year=2020)
        self.client.batteries.car.modifications(
            42, q="320d", year=2020, fuel_type="Diesel", body_type="Sedan"
        )
        self.client.batteries.car.modification(501, role="start_stop", technology="AGM")
        self.client.batteries.moto.search(capacity_ah=12, polarity="left", din_polarity="1")
        self.client.batteries.truck.models(5)
        self.client.batteries.boat.modification(99)
        self.client.batteries.car.search_by_battery(
            capacity_ah=80, technology="AGM", polarity="right", coding_required=True
        )
        self.client.batteries.by_battery(
            vehicle_type="car", case_size="H7/LN4", cca_min=700, din_polarity="0"
        )

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/v1/batteries/brands?vehicle_type=car&q=BMW&year=2020",
                "https://api.fitment-api.com/v1/batteries/brands/7/models?vehicle_type=car&model_group=3%20Series&year=2020",
                "https://api.fitment-api.com/v1/batteries/models/42/modifications?vehicle_type=car&q=320d&year=2020&fuel_type=Diesel&body_type=Sedan",
                "https://api.fitment-api.com/v1/batteries/modifications/501?vehicle_type=car&role=start_stop&technology=AGM",
                "https://api.fitment-api.com/v1/batteries/search?capacity_ah=12&polarity=left&din_polarity=1&vehicle_type=moto",
                "https://api.fitment-api.com/v1/batteries/brands/5/models?vehicle_type=truck",
                "https://api.fitment-api.com/v1/batteries/modifications/99?vehicle_type=boat",
                "https://api.fitment-api.com/v1/batteries/by-battery?capacity_ah=80&technology=AGM&polarity=right&coding_required=1&vehicle_type=car",
                "https://api.fitment-api.com/v1/batteries/by-battery?vehicle_type=car&case_size=H7%2FLN4&cca_min=700&din_polarity=0",
            ],
        )

        with self.assertRaises(ConfigurationError):
            self.client.batteries.brands(vehicle_type="spaceship")

    def test_lamps_service_and_validation(self) -> None:
        self.client.lamps.positions(position_group_id=1, q="Low beam")
        self.client.lamps.brands(vehicle_type="car", q="Audi")
        self.client.lamps.truck.models(5, q="Actros")
        self.client.lamps.modifications(1024, year=2012, q="2.0 TDI")
        self.client.lamps.modification(
            50123, position_group_id=1, position_id=1, technology_id=1, ece_code="H7", bulb_base="PX26d"
        )
        self.client.lamps.search(vehicle_type="car", brand="Audi", year=2012)
        self.client.lamps.car.search_by_lamp(ece_code="H7", bulb_base="PX26d", year=2012)

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/v1/lamps/positions?position_group_id=1&q=Low%20beam",
                "https://api.fitment-api.com/v1/lamps/brands?vehicle_type=car&q=Audi",
                "https://api.fitment-api.com/v1/lamps/brands/5/models?vehicle_type=truck&q=Actros",
                "https://api.fitment-api.com/v1/lamps/models/1024/modifications?year=2012&q=2.0%20TDI",
                "https://api.fitment-api.com/v1/lamps/modifications/50123?position_group_id=1&position_id=1&technology_id=1&ece_code=H7&bulb_base=PX26d",
                "https://api.fitment-api.com/v1/lamps/search?vehicle_type=car&brand=Audi&year=2012",
                "https://api.fitment-api.com/v1/lamps/by-lamp?ece_code=H7&bulb_base=PX26d&year=2012&vehicle_type=car",
            ],
        )

        with self.assertRaises(ConfigurationError):
            self.client.lamps.brands(vehicle_type="boat")

    def test_stats_and_discovery(self) -> None:
        self.client.discovery.root()
        self.client.discovery.openapi()
        self.client.stats.all()
        self.client.me()

        self.assertFalse(hasattr(self.client, "images"))
        self.assertFalse(hasattr(self.client, "coverage"))

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/",
                "https://api.fitment-api.com/openapi.json",
                "https://api.fitment-api.com/v1/stats",
                "https://api.fitment-api.com/v1/me",
            ],
        )


if __name__ == "__main__":
    unittest.main()
