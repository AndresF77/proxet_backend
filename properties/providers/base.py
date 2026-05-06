from abc import ABC, abstractmethod
from typing import Any


class PropertyProvider(ABC):
    """Abstract base class for property data providers.

    To add a new provider, subclass this and implement `fetch_raw` and
    `normalize`. The `fetch` method orchestrates the two steps and is
    intentionally left final so callers always get a normalized dict.
    """

    @abstractmethod
    def fetch_raw(self, address: str) -> dict[str, Any]:
        """Call the provider API and return the raw response payload."""
        ...

    @abstractmethod
    def normalize(self, raw: dict[str, Any]) -> dict[str, Any]:
        """Map provider-specific fields to the standard property schema."""
        ...

    def fetch(self, address: str) -> dict[str, Any]:
        """Fetch and normalize property data for the given address."""
        raw = self.fetch_raw(address)
        return self.normalize(raw)
