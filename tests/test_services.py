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
        self.client.tires.modifications_by_year(34, 2022)
        self.client.tires.tires(567)
        self.client.tires.wheels(567)
        self.client.tires.search_by_tire_size(size="205/55R16", is_stock=True)
        self.client.tires.search_by_wheel_size(drilling="5x112", diameter=17)

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/v1/tires/brands?q=BMW&page=2&limit=25",
                "https://api.fitment-api.com/v1/tires/brands/12/models",
                "https://api.fitment-api.com/v1/tires/models/34/years",
                "https://api.fitment-api.com/v1/tires/models/34/years/2022/modifications",
                "https://api.fitment-api.com/v1/tires/modifications/567/tires",
                "https://api.fitment-api.com/v1/tires/modifications/567/wheels",
                "https://api.fitment-api.com/v1/tires/by-size?size=205%2F55R16&is_stock=1",
                "https://api.fitment-api.com/v1/tires/by-wheel-size?drilling=5x112&diameter=17",
            ],
        )

    def test_moto_tires_service(self) -> None:
        self.client.moto_tires.brands(q="Yamaha")
        self.client.moto_tires.fitment_by_year(10, 2021)
        self.client.moto_tires.search_by_size(size="120/70R17", axle="front")

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/v1/moto-tires/brands?q=Yamaha",
                "https://api.fitment-api.com/v1/moto-tires/models/10/years/2021",
                "https://api.fitment-api.com/v1/moto-tires/by-size?size=120%2F70R17&axle=front",
            ],
        )

    def test_wipers_service(self) -> None:
        self.client.wipers.mounts()
        self.client.wipers.search(brand="Toyota", mount_type="Hook")

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/v1/wipers/mounts",
                "https://api.fitment-api.com/v1/wipers/search?brand=Toyota&mount_type=Hook",
            ],
        )

    def test_batteries_service_and_validation(self) -> None:
        self.client.batteries.transport_types()
        self.client.batteries.car.brands(q="Audi", year=2022)
        # Deprecated `cars` alias should normalize to `car`
        self.client.batteries.cars.brands(q="BMW")
        self.client.batteries.car.models(5, model_group="Golf", year=2021)
        self.client.batteries.car.modifications(
            10, q="TDI", year=2021, fuel_type="Diesel", body_type="Hatchback"
        )
        self.client.batteries.car.modification(99, role="start_stop", technology="AGM")
        self.client.batteries.moto.search(capacity_ah=12, polarity="left")
        self.client.batteries.truck.models(5)
        self.client.batteries.boat.modification(99)
        self.client.batteries.car.search_by_battery(
            capacity_ah=70, technology="AGM", polarity="right", coding_required=True
        )
        self.client.batteries.by_battery("car", case_size="H6/LN3", cca_min=680)

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/v1/batteries/transport-types",
                "https://api.fitment-api.com/v1/batteries/car/brands?q=Audi&year=2022",
                "https://api.fitment-api.com/v1/batteries/car/brands?q=BMW",
                "https://api.fitment-api.com/v1/batteries/car/brands/5/models?model_group=Golf&year=2021",
                "https://api.fitment-api.com/v1/batteries/car/models/10/modifications?q=TDI&year=2021&fuel_type=Diesel&body_type=Hatchback",
                "https://api.fitment-api.com/v1/batteries/car/modifications/99?role=start_stop&technology=AGM",
                "https://api.fitment-api.com/v1/batteries/moto/search?capacity_ah=12&polarity=left",
                "https://api.fitment-api.com/v1/batteries/truck/brands/5/models",
                "https://api.fitment-api.com/v1/batteries/boat/modifications/99",
                "https://api.fitment-api.com/v1/batteries/car/by-battery?capacity_ah=70&technology=AGM&polarity=right&coding_required=1",
                "https://api.fitment-api.com/v1/batteries/car/by-battery?case_size=H6%2FLN3&cca_min=680",
            ],
        )

        with self.assertRaises(ConfigurationError):
            self.client.batteries.brands("spaceship")

    def test_lamps_service(self) -> None:
        self.client.lamps.vehicle_kinds()
        self.client.lamps.positions(q="Headlight")
        self.client.lamps.technologies()
        self.client.lamps.brands(kind_id=1, q="VW")
        self.client.lamps.lamps(42, ece_code="H7")
        self.client.lamps.search_by_lamp(ece_code="H7", year=2020)

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/v1/lamps/vehicle-kinds",
                "https://api.fitment-api.com/v1/lamps/positions?q=Headlight",
                "https://api.fitment-api.com/v1/lamps/technologies",
                "https://api.fitment-api.com/v1/lamps/brands?kind_id=1&q=VW",
                "https://api.fitment-api.com/v1/lamps/modifications/42/lamps?ece_code=H7",
                "https://api.fitment-api.com/v1/lamps/by-lamp?ece_code=H7&year=2020",
            ],
        )

    def test_images_service_and_batch_validation(self) -> None:
        self.client.images.search("Michelin", "Pilot Sport 5", image_type="tire")
        self.client.images.batch(
            [
                {"brand": "Michelin", "model": "Pilot Sport 5", "type": "tire"},
                {"brand": "BBS", "model": "CH-R", "type": "disk"},
            ]
        )

        self.assertEqual(
            self.transport.calls[0]["url"],
            "https://api.fitment-api.com/v1/images/search?brand=Michelin&model=Pilot%20Sport%205&type=tire",
        )
        self.assertEqual(self.transport.calls[1]["method"], "POST")
        self.assertEqual(
            self.transport.calls[1]["url"],
            "https://api.fitment-api.com/v1/images/batch",
        )
        self.assertEqual(
            json.loads(self.transport.calls[1]["body"].decode("utf-8")),
            {
                "items": [
                    {"brand": "Michelin", "model": "Pilot Sport 5", "type": "tire"},
                    {"brand": "BBS", "model": "CH-R", "type": "disk"},
                ]
            },
        )

        with self.assertRaises(ConfigurationError):
            self.client.images.batch([])
        with self.assertRaises(ConfigurationError):
            self.client.images.batch([{"brand": "A", "model": "B"}] * 51)

    def test_coverage_stats_and_discovery(self) -> None:
        self.client.coverage.brands("tires")
        self.client.coverage.models("batteries", 7, transport_type="car")
        self.client.stats.all()
        self.client.discovery.openapi()
        self.client.me()

        self.assertEqual(
            self._urls(),
            [
                "https://api.fitment-api.com/v1/coverage/tires/brands",
                "https://api.fitment-api.com/v1/coverage/batteries/brands/7/models?type=car",
                "https://api.fitment-api.com/v1/_stats",
                "https://api.fitment-api.com/openapi.json",
                "https://api.fitment-api.com/v1/me",
            ],
        )


if __name__ == "__main__":
    unittest.main()
