"""Polymorphic VendorAdapter registry (avoids any if vendor == ... branching in core)."""

from __future__ import annotations

from app.adapters.base import AdapterCapabilities, VendorAdapter
from app.adapters.errors import AdapterIntegrationError
from app.adapters.hpe_instant_on import HpeInstantOnAdapter
from app.adapters.mock_adapter import MockAdapter


class AdapterRegistry:
    """Stores and resolves registered VendorAdapter instances by vendor_code."""

    def __init__(self) -> None:
        self._adapters: dict[str, VendorAdapter] = {}

    def register(self, adapter: VendorAdapter) -> None:
        self._adapters[adapter.vendor_code] = adapter

    def get(self, vendor_code: str) -> VendorAdapter:
        adapter = self._adapters.get(vendor_code)
        if adapter is None:
            raise AdapterIntegrationError(
                "unknown_vendor",
                f"Vendor adapter '{vendor_code}' is not registered.",
            )
        return adapter

    def list_capabilities(self) -> list[AdapterCapabilities]:
        return [adapter.capabilities() for adapter in self._adapters.values()]


def build_default_registry() -> AdapterRegistry:
    """Create the default PoC AdapterRegistry with MockAdapter and HpeInstantOnAdapter."""
    registry = AdapterRegistry()
    registry.register(MockAdapter())
    registry.register(HpeInstantOnAdapter())
    return registry
