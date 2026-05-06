import os
from typing import Any

import requests

from .base import PropertyProvider

_SQ_FT_PER_ACRE = 43_560


class Provider1(PropertyProvider):
    """Adapter for Provider 1 (https://property-detail-api.fly.dev/provider-1)."""

    BASE_URL: str = os.getenv(
        "PROVIDER_1_BASE_URL",
        "https://property-detail-api.fly.dev/provider-1/property",
    )
    API_KEY: str = os.getenv(
        "PROVIDER_1_API_KEY",
        "3e1a9f18-86c7-4e11-babe-4fd2c7e5e12d",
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
        features = data.get("features", {})

        lot_sq_ft = data.get("lotSizeSqFt")
        lot_acres = round(lot_sq_ft / _SQ_FT_PER_ACRE, 2) if lot_sq_ft else None

        return {
            "normalizedAddress": data.get("formattedAddress"),
            "squareFootage": data.get("squareFootage"),
            "lotSizeAcres": lot_acres,
            "yearBuilt": data.get("yearBuilt"),
            "propertyType": data.get("propertyType"),
            "bedrooms": data.get("bedrooms"),
            "bathrooms": data.get("bathrooms"),
            "roomCount": features.get("roomCount"),
            "septicSystem": features.get("septicSystem"),
            "lastSalePrice": data.get("lastSalePrice"),
            "cached": raw.get("cached", False),
        }
