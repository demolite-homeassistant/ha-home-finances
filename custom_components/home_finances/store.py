"""Persistent storage for the Home Finances integration."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import STORAGE_KEY, STORAGE_VERSION


class FinancesStore:
    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._data: dict[str, Any] = {}

    @property
    def data(self) -> dict[str, Any]:
        return self._data

    async def async_load(self) -> None:
        """
        Load stored data or start empty.
        """
        self._data = await self._store.async_load() or {}

    async def async_save(self) -> None:
        """
        Persist the current data.
        """
        await self._store.async_save(self._data)
