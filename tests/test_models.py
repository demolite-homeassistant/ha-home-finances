"""Behaviour tests for storing the budget."""

from __future__ import annotations

import unittest

from core.models import SAVINGS_CATEGORY_ID, Budget

from .builders import BudgetBuilder


class SavingsCategoryTests(unittest.TestCase):
    def test_new_budget_has_savings_category(self) -> None:
        self.assertIsNotNone(Budget().find_category(SAVINGS_CATEGORY_ID))

    def test_stored_budget_without_savings_gets_it_back(self) -> None:
        budget = Budget.from_dict({"categories": [{"id": "other", "name": "Other"}]})
        self.assertIsNotNone(budget.find_category(SAVINGS_CATEGORY_ID))

    def test_renamed_savings_category_keeps_its_name(self) -> None:
        data = {"categories": [{"id": SAVINGS_CATEGORY_ID, "name": "Sparen"}]}
        budget = Budget.from_dict(data)
        self.assertEqual(budget.find_category(SAVINGS_CATEGORY_ID).name, "Sparen")
        self.assertEqual(len(budget.categories), 1)


class RoundTripTests(unittest.TestCase):
    def test_budget_survives_storage_unchanged(self) -> None:
        budget = BudgetBuilder().person("a", "2.5").income("a", "1234.56").savings("a", "10").rounding("50").build()
        budget.items[0].category_id = None
        budget.items[0].note = "note"
        stored = budget.to_dict()
        self.assertEqual(Budget.from_dict(stored).to_dict(), stored)

    def test_amounts_are_stored_as_strings(self) -> None:
        stored = BudgetBuilder().person("a").income("a", "0.10").build().to_dict()
        self.assertEqual(stored["items"][0]["amount"], "0.10")


if __name__ == "__main__":
    unittest.main()
