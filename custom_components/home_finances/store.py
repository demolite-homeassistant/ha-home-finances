"""Persistent storage for the Home Finances integration."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import STORAGE_KEY, STORAGE_VERSION
from .core.models import Budget


class FinancesStore:
    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._budget = Budget()

    @property
    def budget(self) -> Budget:
        return self._budget

    async def async_load(self) -> None:
        """
        Load the stored budget or start with an empty one.
        """
        self._budget = Budget.from_dict(await self._store.async_load() or {})

    async def async_save(self) -> None:
        """
        Persist the current budget.
        """
        await self._store.async_save(self._budget.to_dict())
