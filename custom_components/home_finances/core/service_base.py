"""Shared base for services working on the budget."""

from __future__ import annotations

from collections.abc import Callable
from uuid import uuid4

from .errors import NotFoundError
from .models import Budget, Category, Item, Person
from .repository import BudgetRepository


def new_id() -> str:
    """
    Return a new random id.
    """
    return uuid4().hex


class ServiceBase:
    def __init__(self, repository: BudgetRepository, id_factory: Callable[[], str] = new_id) -> None:
        self._repository = repository
        self._new_id = id_factory

    @property
    def budget(self) -> Budget:
        return self._repository.budget

    def _get_person(self, person_id: str) -> Person:
        """
        Return the person or raise when it does not exist.
        """
        return _require(self.budget.find_person(person_id), "Person")

    def _get_category(self, category_id: str) -> Category:
        """
        Return the category or raise when it does not exist.
        """
        return _require(self.budget.find_category(category_id), "Category")

    def _get_item(self, item_id: str) -> Item:
        """
        Return the item or raise when it does not exist.
        """
        return _require(self.budget.find_item(item_id), "Item")


def _require[T](value: T | None, label: str) -> T:
    """
    Return the value or raise a not found error for the label.
    """
    if value is None:
        raise NotFoundError(f"{label} not found.")
    return value
