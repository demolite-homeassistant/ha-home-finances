"""Test doubles for the Home Finances logic."""

from __future__ import annotations

from core.models import Budget


class FakeBudgetRepository:
    def __init__(self, budget: Budget | None = None) -> None:
        self._budget = budget or Budget()
        self.save_count = 0

    @property
    def budget(self) -> Budget:
        return self._budget

    async def async_save(self) -> None:
        """
        Count save calls instead of persisting.
        """
        self.save_count += 1


class SequentialIds:
    def __init__(self) -> None:
        self._count = 0

    def __call__(self) -> str:
        """
        Return the next predictable id.
        """
        self._count += 1
        return f"id{self._count}"
