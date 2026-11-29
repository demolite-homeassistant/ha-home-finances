"""Monthly budget calculation for Home Finances."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict, dataclass
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from typing import Any

from .models import Budget, Item, ItemType, Person

_ZERO = Decimal(0)
_CENT = Decimal("0.01")
_HUNDRED = Decimal(100)


@dataclass(frozen=True)
class PersonResult:
    person_id: str
    monthly_income: Decimal
    percentage: Decimal
    percentage_adjust: Decimal
    percentage_result: Decimal
    weighted_monthly: Decimal
    solo_spending: Decimal
    savings: Decimal
    remaining: Decimal
    income_percentage: Decimal | None


@dataclass(frozen=True)
class BudgetResult:
    total_income: Decimal
    shared_spending: Decimal
    buffer: Decimal
    equal_split: bool
    share_out_of_range: bool
    people: list[PersonResult]

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize the result with amounts and percentages as strings.
        """
        return _decimals_to_strings(asdict(self))


@dataclass(frozen=True)
class _Household:
    total_income: Decimal
    shared_spending: Decimal
    people_count: int
    rounding_step: Decimal

    @property
    def equal_split(self) -> bool:
        return self.total_income == _ZERO

    def base_share(self, income: Decimal) -> Decimal:
        """
        Return the exact income share as a fraction, split equally when there is no income.
        """
        if self.equal_split:
            return Decimal(1) / self.people_count
        return income / self.total_income

    def share_adjust(self, person: Person) -> Decimal:
        """
        Return the offset as a fraction, ignored when splitting equally.
        """
        if self.equal_split:
            return _ZERO
        return person.offset / _HUNDRED

    def result_share(self, person: Person, income: Decimal) -> Decimal:
        """
        Return the exact share including the offset, as a fraction.
        """
        return self.base_share(income) + self.share_adjust(person)


def calculate_budget(budget: Budget) -> BudgetResult:
    """
    Calculate all monthly household and per-person values of the budget.
    """
    incomes = _monthly_incomes(budget)
    household = _household(budget, incomes)
    results = [
        _calculate_person(budget, person, incomes[person.id], household)
        for person in budget.people
    ]
    shared_spending = to_cents(household.shared_spending)
    weighted_total = sum((result.weighted_monthly for result in results), _ZERO)
    return BudgetResult(
        total_income=to_cents(household.total_income),
        shared_spending=shared_spending,
        buffer=weighted_total - shared_spending,
        equal_split=household.equal_split,
        share_out_of_range=not all(
            is_share_in_range(household.result_share(person, incomes[person.id]))
            for person in budget.people
        ),
        people=results,
    )


def result_shares(budget: Budget) -> dict[str, Decimal]:
    """
    Return the exact share of each person including the offset, as a fraction.
    """
    incomes = _monthly_incomes(budget)
    household = _household(budget, incomes)
    return {person.id: household.result_share(person, incomes[person.id]) for person in budget.people}


def is_share_in_range(share: Decimal) -> bool:
    """
    Return whether a share fraction lies between 0% and 100%.
    """
    return _ZERO <= share <= Decimal(1)


def to_cents(value: Decimal) -> Decimal:
    """
    Round a value half up to cents.
    """
    return value.quantize(_CENT, rounding=ROUND_HALF_UP)


def round_up_to_step(value: Decimal, step: Decimal) -> Decimal:
    """
    Round a value up to the next multiple of the step, or to cents when the step is 0.
    """
    if step == _ZERO:
        return to_cents(value)
    return to_cents((value / step).to_integral_value(rounding=ROUND_CEILING) * step)


def monthly_sum(items: Iterable[Item]) -> Decimal:
    """
    Return the exact sum of the monthly amounts of the items.
    """
    return sum((item.monthly_amount for item in items), _ZERO)


def _monthly_incomes(budget: Budget) -> dict[str, Decimal]:
    """
    Return the exact monthly income of each person.
    """
    return {
        person.id: monthly_sum(budget.items_of(ItemType.INCOME, person.id))
        for person in budget.people
    }


def _household(budget: Budget, incomes: dict[str, Decimal]) -> _Household:
    """
    Collect the household totals needed for each person.
    """
    return _Household(
        total_income=sum(incomes.values(), _ZERO),
        shared_spending=monthly_sum(budget.items_of(ItemType.SHARED)),
        people_count=len(budget.people),
        rounding_step=budget.settings.rounding_step,
    )


def _calculate_person(
    budget: Budget, person: Person, income: Decimal, household: _Household
) -> PersonResult:
    """
    Calculate the monthly values of one person.
    """
    base_share = household.base_share(income)
    adjust = household.share_adjust(person)
    share = base_share + adjust
    weighted = round_up_to_step(household.shared_spending * share, household.rounding_step)
    solo_items = budget.items_of(ItemType.SOLO, person.id)
    solo_spending = monthly_sum(item for item in solo_items if not item.is_savings)
    savings = monthly_sum(item for item in solo_items if item.is_savings)
    remaining = to_cents(income - weighted - solo_spending - savings)
    return PersonResult(
        person_id=person.id,
        monthly_income=to_cents(income),
        percentage=_to_percent(base_share),
        percentage_adjust=_to_percent(adjust),
        percentage_result=_to_percent(share),
        weighted_monthly=weighted,
        solo_spending=to_cents(solo_spending),
        savings=to_cents(savings),
        remaining=remaining,
        income_percentage=_income_percentage(remaining, income),
    )


def _income_percentage(remaining: Decimal, income: Decimal) -> Decimal | None:
    """
    Return the remaining amount as a percentage of the income, or None without income.
    """
    if income == _ZERO:
        return None
    return _to_percent(remaining / income)


def _to_percent(fraction: Decimal) -> Decimal:
    """
    Convert a fraction into a percentage with 2 decimals.
    """
    return to_cents(fraction * _HUNDRED)


def _decimals_to_strings(value: Any) -> Any:
    """
    Replace all Decimal values in nested dicts and lists by strings.
    """
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, dict):
        return {key: _decimals_to_strings(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_decimals_to_strings(item) for item in value]
    return value
