"""Helpers to build budgets for tests."""

from __future__ import annotations

from decimal import Decimal

from core.models import SAVINGS_CATEGORY_ID, Budget, Category, Divider, Item, ItemType, Person, Settings

OTHER_CATEGORY_ID = "other"


class BudgetBuilder:
    def __init__(self) -> None:
        self._budget = Budget(categories=[Category(OTHER_CATEGORY_ID, "Other")])

    def person(self, person_id: str, offset: str = "0") -> BudgetBuilder:
        """
        Add a person linked to a person entity named after the id.
        """
        self._budget.people.append(Person(person_id, f"person.{person_id}", Decimal(offset)))
        return self

    def income(self, person_id: str, amount: str, divider: Divider = Divider.MONTHLY) -> BudgetBuilder:
        """
        Add an income item for the person.
        """
        return self._add(Item("", ItemType.INCOME, "", Decimal(amount), divider, OTHER_CATEGORY_ID, person_id))

    def solo(self, person_id: str, amount: str, divider: Divider = Divider.MONTHLY) -> BudgetBuilder:
        """
        Add a solo expense for the person.
        """
        return self._add(Item("", ItemType.SOLO, "", Decimal(amount), divider, OTHER_CATEGORY_ID, person_id))

    def savings(self, person_id: str, amount: str) -> BudgetBuilder:
        """
        Add a monthly solo expense in the savings category for the person.
        """
        return self._add(Item("", ItemType.SOLO, "", Decimal(amount), Divider.MONTHLY, SAVINGS_CATEGORY_ID, person_id))

    def shared(self, amount: str, divider: Divider = Divider.MONTHLY) -> BudgetBuilder:
        """
        Add a shared expense.
        """
        return self._add(Item("", ItemType.SHARED, "", Decimal(amount), divider, OTHER_CATEGORY_ID))

    def rounding(self, step: str) -> BudgetBuilder:
        """
        Set the rounding step.
        """
        self._budget.settings = Settings(Decimal(step))
        return self

    def build(self) -> Budget:
        """
        Return the built budget.
        """
        return self._budget

    def _add(self, item: Item) -> BudgetBuilder:
        """
        Add the item with a generated id and name.
        """
        item.id = item.name = f"i{len(self._budget.items)}"
        self._budget.items.append(item)
        return self
