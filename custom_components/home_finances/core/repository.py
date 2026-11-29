"""Repository definition for budget persistence."""

from __future__ import annotations

from typing import Protocol

from .models import Budget


class BudgetRepository(Protocol):
    @property
    def budget(self) -> Budget: ...

    async def async_save(self) -> None:
        """
        Persist the current budget.
        """
        ...
