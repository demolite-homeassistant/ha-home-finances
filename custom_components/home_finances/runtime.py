"""Runtime services of a loaded Home Finances config entry."""

from __future__ import annotations

from dataclasses import dataclass

from .core.item_service import ItemService
from .core.setup_service import SetupService
from .store import FinancesStore


@dataclass(frozen=True)
class HomeFinancesRuntime:
    store: FinancesStore
    setup: SetupService
    items: ItemService
