import os
from typing import Any

import requests

from .base import PropertyProvider


class Provider2(PropertyProvider):
    """Adapter for Provider 2 (https://property-detail-api.fly.dev/provider-2)."""

    BASE_URL: str = os.getenv(
        "PROVIDER_2_BASE_URL",
        "https://property-detail-api.fly.dev/provider-2/property",
    )
    API_KEY: str = os.getenv(
        "PROVIDER_2_API_KEY",
        "9f3b5c32-77a4-423c-b63f-90c123e6c1a8",
    )

    def fetch_raw(self, address: str) -> dict[str, Any]:
        response = requests.get(
            self.BASE_URL,
            params={"address": address},
            headers={"X-API-KEY": self.API_KEY, "Accept": "application/json"},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    def normalize(self, raw: dict[str, Any]) -> dict[str, Any]:
        data = raw.get("data", {})

        return {
            "normalizedAddress": data.get("NormalizedAddress"),
            "squareFootage": data.get("SquareFootage"),
            "lotSizeAcres": data.get("LotSizeAcres"),
            "yearBuilt": data.get("YearConstructed"),
            "propertyType": data.get("PropertyType"),
            "bedrooms": data.get("Bedrooms"),
            "bathrooms": data.get("Bathrooms"),
            "roomCount": data.get("RoomCount"),
            "septicSystem": data.get("SepticSystem"),
            "lastSalePrice": data.get("LastSalePrice"),
            "cached": raw.get("cached", False),
        }
