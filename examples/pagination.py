"""Auto-pagination example across multiple pages."""

from fitment_api import FitmentClient

with FitmentClient.demo() as client:
    count = 0
    for brand in client.paginate(
        lambda page: client.tires.brands(page=page, limit=20),
        max_pages=3,
    ):
        print(f"- {brand.get('name')}")
        count += 1

    print(f"Fetched {count} brands total.")
