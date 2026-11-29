"""Behaviour tests for the monthly budget calculation."""

from __future__ import annotations

import unittest
from decimal import Decimal

from core.calculation import calculate_budget
from core.models import Divider

from .builders import BudgetBuilder

D = Decimal


def sheet_budget(builder: BudgetBuilder | None = None) -> BudgetBuilder:
    """
    Return the budget of the original spreadsheet.
    """
    return (
        (builder or BudgetBuilder())
        .person("a")
        .person("b")
        .income("a", "3461")
        .income("b", "3440")
        .shared("2100")
        .solo("a", "244.23")
        .solo("b", "104.93")
        .savings("a", "638.59")
        .savings("b", "850")
        .rounding("50")
    )


class SpreadsheetTests(unittest.TestCase):
    def setUp(self) -> None:
        self.result = calculate_budget(sheet_budget().build())
        self.a, self.b = self.result.people

    def test_household_totals(self) -> None:
        self.assertEqual(self.result.total_income, D("6901.00"))
        self.assertEqual(self.result.shared_spending, D("2100.00"))
        self.assertFalse(self.result.equal_split)

    def test_percentages_follow_income(self) -> None:
        self.assertEqual((self.a.percentage, self.b.percentage), (D("50.15"), D("49.85")))
        self.assertEqual((self.a.percentage_result, self.b.percentage_result), (D("50.15"), D("49.85")))

    def test_weighted_is_rounded_up_to_step(self) -> None:
        self.assertEqual((self.a.weighted_monthly, self.b.weighted_monthly), (D("1100.00"), D("1050.00")))

    def test_savings_are_separate_from_solo_spending(self) -> None:
        self.assertEqual((self.a.solo_spending, self.a.savings), (D("244.23"), D("638.59")))
        self.assertEqual((self.b.solo_spending, self.b.savings), (D("104.93"), D("850.00")))

    def test_remaining_and_income_percentage(self) -> None:
        self.assertEqual((self.a.remaining, self.b.remaining), (D("1478.18"), D("1435.07")))
        self.assertEqual((self.a.income_percentage, self.b.income_percentage), (D("42.71"), D("41.72")))

    def test_buffer_is_overpaid_rounding(self) -> None:
        self.assertEqual(self.result.buffer, D("50.00"))


class RoundingTests(unittest.TestCase):
    def test_step_zero_rounds_to_cents_only(self) -> None:
        result = calculate_budget(sheet_budget().rounding("0").build())
        weighted = [person.weighted_monthly for person in result.people]
        self.assertEqual(weighted, [D("1053.20"), D("1046.80")])
        self.assertEqual(result.buffer, D("0.00"))

    def test_exact_multiple_is_not_rounded_up(self) -> None:
        budget = BudgetBuilder().person("a").person("b").income("a", "1000").income("b", "1000")
        result = calculate_budget(budget.shared("2100").rounding("50").build())
        self.assertEqual([person.weighted_monthly for person in result.people], [D("1050.00")] * 2)


class OffsetTests(unittest.TestCase):
    def test_offset_moves_share(self) -> None:
        builder = BudgetBuilder().person("a", "-5").person("b", "5")
        builder.income("a", "1000").income("b", "1000").shared("1000")
        a, b = calculate_budget(builder.build()).people
        self.assertEqual((a.percentage_adjust, a.percentage_result), (D("-5.00"), D("45.00")))
        self.assertEqual((a.weighted_monthly, b.weighted_monthly), (D("450.00"), D("550.00")))

    def test_income_change_outside_range_is_flagged(self) -> None:
        builder = BudgetBuilder().person("a", "-15").person("b", "15")
        builder.income("a", "100").income("b", "1900").shared("1000")
        result = calculate_budget(builder.build())
        self.assertTrue(result.share_out_of_range)
        self.assertEqual(result.people[0].percentage_result, D("-10.00"))
        self.assertEqual(result.people[1].percentage_result, D("110.00"))

    def test_shares_in_range_are_not_flagged(self) -> None:
        self.assertFalse(calculate_budget(sheet_budget().build()).share_out_of_range)

    def test_three_people(self) -> None:
        builder = BudgetBuilder().person("a").person("b").person("c")
        builder.income("a", "2000").income("b", "1000").income("c", "1000").shared("1000")
        weighted = [person.weighted_monthly for person in calculate_budget(builder.build()).people]
        self.assertEqual(weighted, [D("500.00"), D("250.00"), D("250.00")])


class EqualSplitTests(unittest.TestCase):
    def setUp(self) -> None:
        builder = BudgetBuilder().person("a", "10").person("b", "-10").shared("900").rounding("50")
        self.result = calculate_budget(builder.build())

    def test_no_income_splits_equally_and_ignores_offsets(self) -> None:
        self.assertTrue(self.result.equal_split)
        for person in self.result.people:
            self.assertEqual(person.percentage_result, D("50.00"))
            self.assertEqual(person.percentage_adjust, D("0.00"))
            self.assertEqual(person.weighted_monthly, D("450.00"))

    def test_income_percentage_is_empty_without_income(self) -> None:
        self.assertIsNone(self.result.people[0].income_percentage)


class DividerTests(unittest.TestCase):
    def test_monthly_amounts(self) -> None:
        expected = {
            Divider.WEEKLY: D("520.00"),
            Divider.MONTHLY: D("120.00"),
            Divider.BI_MONTHLY: D("60.00"),
            Divider.QUARTERLY: D("40.00"),
            Divider.HALF_YEARLY: D("20.00"),
            Divider.YEARLY: D("10.00"),
        }
        for divider, monthly in expected.items():
            with self.subTest(divider=divider):
                budget = BudgetBuilder().person("a").income("a", "120", divider).build()
                self.assertEqual(calculate_budget(budget).people[0].monthly_income, monthly)

    def test_weekly_keeps_precision_until_the_end(self) -> None:
        budget = BudgetBuilder().person("a").income("a", "1000").solo("a", "10", Divider.WEEKLY).build()
        person = calculate_budget(budget).people[0]
        self.assertEqual(person.solo_spending, D("43.33"))
        self.assertEqual(person.remaining, D("956.67"))


class SerializationTests(unittest.TestCase):
    def test_result_uses_strings_for_amounts(self) -> None:
        data = calculate_budget(sheet_budget().build()).to_dict()
        self.assertEqual(data["buffer"], "50.00")
        self.assertEqual(data["people"][0]["remaining"], "1478.18")
        self.assertFalse(data["equal_split"])


class EmptyBudgetTests(unittest.TestCase):
    def test_no_people(self) -> None:
        result = calculate_budget(BudgetBuilder().build())
        self.assertEqual(result.people, [])
        self.assertEqual(result.buffer, D("0.00"))


if __name__ == "__main__":
    unittest.main()
