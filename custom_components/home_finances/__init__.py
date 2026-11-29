"""The Home Finances integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN
from .panel import async_register_panel, async_unregister_panel
from .store import FinancesStore

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type HomeFinancesConfigEntry = ConfigEntry[FinancesStore]


async def async_setup_entry(hass: HomeAssistant, entry: HomeFinancesConfigEntry) -> bool:
    """
    Load stored data and register the sidebar panel.
    """
    store = FinancesStore(hass)
    await store.async_load()
    entry.runtime_data = store

    await async_register_panel(hass)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: HomeFinancesConfigEntry) -> bool:
    """
    Remove the sidebar panel.
    """
    async_unregister_panel(hass)
    return True
