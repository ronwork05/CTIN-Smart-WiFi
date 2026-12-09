"""Adapter package for vendor-agnostic Captive Portal / AAA integration."""

from app.adapters.base import (
    ActionType,
    AdapterCapabilities,
    DeclineAction,
    EntryContext,
    GrantAction,
    ValidatedGrantTarget,
    VendorAdapter,
)
from app.adapters.errors import (
    AdapterError,
    AdapterIntegrationError,
    AdapterValidationError,
    InvalidGrantTargetError,
)
from app.adapters.hpe_instant_on import HpeInstantOnAdapter
from app.adapters.mock_adapter import MockAdapter
from app.adapters.registry import AdapterRegistry, build_default_registry

__all__ = [
    "ActionType",
    "AdapterCapabilities",
    "AdapterError",
    "AdapterIntegrationError",
    "AdapterRegistry",
    "AdapterValidationError",
    "DeclineAction",
    "EntryContext",
    "GrantAction",
    "HpeInstantOnAdapter",
    "InvalidGrantTargetError",
    "MockAdapter",
    "ValidatedGrantTarget",
    "VendorAdapter",
    "build_default_registry",
]
