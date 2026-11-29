"""Behaviour tests for the validation rules."""

from __future__ import annotations

import unittest
from dataclasses import replace
from decimal import Decimal

from core.errors import ValidationError
from core.models import SAVINGS_CATEGORY_ID, Category, Divider, Item, ItemType, Person
from core.validation import (
    validate_category_name,
    validate_category_removal,
    validate_item,
    validate_offsets,
    validate_person,
    validate_person_removal,
    validate_rounding_step,
)

from .builders import OTHER_CATEGORY_ID, BudgetBuilder

D = Decimal


def income_item(**changes) -> Item:
    """
    Return a valid income item for person a with the given changes.
    """
    item = Item("new", ItemType.INCOME, "Salary", D("100"), Divider.MONTHLY, OTHER_CATEGORY_ID, "a")
    return replace(item, **changes)


class ItemTests(unittest.TestCase):
    def setUp(self) -> None:
        self.budget = BudgetBuilder().person("a").build()

    def test_valid_item(self) -> None:
        validate_item(income_item(), self.budget)

    def test_invalid_values(self) -> None:
        cases = {
            "empty name": {"name": "  "},
            "zero amount": {"amount": D("0")},
            "negative amount": {"amount": D("-1")},
            "three decimals": {"amount": D("1.234")},
            "missing person": {"person_id": None},
            "unknown person": {"person_id": "x"},
            "unknown category": {"category_id": "x"},
            "missing category on create": {"category_id": None},
        }
        for case, changes in cases.items():
            with self.subTest(case=case), self.assertRaises(ValidationError):
                validate_item(income_item(**changes), self.budget)

    def test_trailing_zeros_count_as_two_decimals(self) -> None:
        validate_item(income_item(amount=D("1.500")), self.budget)

    def test_shared_expense_has_no_person(self) -> None:
        shared = income_item(type=ItemType.SHARED, person_id=None)
        validate_item(shared, self.budget)
        with self.assertRaises(ValidationError):
            validate_item(replace(shared, person_id="a"), self.budget)

    def test_uncategorized_item_may_stay_uncategorized(self) -> None:
        stored = income_item(category_id=None)
        validate_item(replace(stored, name="Bonus"), self.budget, previous=stored)

    def test_category_cannot_be_removed_on_edit(self) -> None:
        stored = income_item()
        with self.assertRaises(ValidationError):
            validate_item(replace(stored, category_id=None), self.budget, previous=stored)


class RoundingStepTests(unittest.TestCase):
    def test_valid_steps(self) -> None:
        for step in ("0", "50", "0.5"):
            validate_rounding_step(D(step))

    def test_invalid_steps(self) -> None:
        for step in ("-1", "0.001"):
            with self.subTest(step=step), self.assertRaises(ValidationError):
                validate_rounding_step(D(step))


class OffsetTests(unittest.TestCase):
    def budget(self, offset_a: str, offset_b: str):
        """
        Return a budget with two people earning 1000 each and the given offsets.
        """
        builder = BudgetBuilder().person("a", offset_a).person("b", offset_b)
        return builder.income("a", "1000").income("b", "1000").build()

    def test_offsets_adding_up_to_zero(self) -> None:
        validate_offsets(self.budget("2.5", "-2.5"))

    def test_offsets_must_add_up_to_zero(self) -> None:
        with self.assertRaises(ValidationError):
            validate_offsets(self.budget("5", "0"))

    def test_offsets_have_two_decimals(self) -> None:
        with self.assertRaises(ValidationError):
            validate_offsets(self.budget("0.125", "-0.125"))

    def test_result_must_stay_between_0_and_100(self) -> None:
        validate_offsets(self.budget("50", "-50"))
        with self.assertRaises(ValidationError):
            validate_offsets(self.budget("51", "-51"))

    def test_range_is_ignored_on_equal_split(self) -> None:
        budget = BudgetBuilder().person("a", "60").person("b", "-60").build()
        validate_offsets(budget)


class PersonTests(unittest.TestCase):
    def setUp(self) -> None:
        self.budget = BudgetBuilder().person("a").build()

    def test_new_person_entity(self) -> None:
        validate_person(Person("b", "person.b"), self.budget)

    def test_entity_must_be_a_person(self) -> None:
        with self.assertRaises(ValidationError):
            validate_person(Person("b", "sensor.b"), self.budget)

    def test_entity_used_only_once(self) -> None:
        with self.assertRaises(ValidationError):
            validate_person(Person("b", "person.a"), self.budget)

    def test_existing_person_can_be_validated_again(self) -> None:
        validate_person(self.budget.people[0], self.budget)

    def test_removal_needs_zero_offset(self) -> None:
        validate_person_removal(Person("a", "person.a"))
        with self.assertRaises(ValidationError):
            validate_person_removal(Person("a", "person.a", D("1")))


class CategoryTests(unittest.TestCase):
    def test_name_required(self) -> None:
        validate_category_name("Food")
        with self.assertRaises(ValidationError):
            validate_category_name(" ")

    def test_savings_cannot_be_deleted(self) -> None:
        validate_category_removal(Category("food", "Food"))
        with self.assertRaises(ValidationError):
            validate_category_removal(Category(SAVINGS_CATEGORY_ID, "Savings"))


if __name__ == "__main__":
    unittest.main()
