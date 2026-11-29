"""The Home Finances integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN
from .core.item_service import ItemService
from .core.setup_service import SetupService
from .panel import async_register_panel, async_unregister_panel
from .runtime import HomeFinancesRuntime
from .store import FinancesStore
from .websocket_api import async_register_websocket_commands

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type HomeFinancesConfigEntry = ConfigEntry[HomeFinancesRuntime]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """
    Register the websocket commands once, since they cannot be removed.
    """
    async_register_websocket_commands(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HomeFinancesConfigEntry) -> bool:
    """
    Load the stored budget, create the services and register the sidebar panel.
    """
    store = FinancesStore(hass)
    await store.async_load()
    entry.runtime_data = HomeFinancesRuntime(store, SetupService(store), ItemService(store))

    await async_register_panel(hass)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: HomeFinancesConfigEntry) -> bool:
    """
    Remove the sidebar panel.
    """
    async_unregister_panel(hass)
    return True
