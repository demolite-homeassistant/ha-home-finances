"""Validation rules for Home Finances."""

from __future__ import annotations

from decimal import Decimal

from .calculation import is_share_in_range, result_shares
from .errors import ValidationError
from .models import Budget, Category, Item, Person

_ZERO = Decimal(0)
_MAX_DECIMALS = 2
_PERSON_DOMAIN_PREFIX = "person."


def validate_item(item: Item, budget: Budget, previous: Item | None = None) -> None:
    """
    Validate an item, allowing a missing category only when the stored item had none.
    """
    _require_text(item.name, "Name")
    _require_positive_amount(item.amount, "Amount")
    _validate_item_person(item, budget)
    _validate_item_category(item, budget, previous)


def validate_rounding_step(step: Decimal) -> None:
    """
    Validate that the rounding step is 0 or a positive amount with at most 2 decimals.
    """
    _require_decimals(step, "Rounding step")
    if step < _ZERO:
        raise ValidationError("Rounding step must not be negative.")


def validate_offsets(budget: Budget) -> None:
    """
    Validate that the offsets add up to 0 and keep every result share between 0% and 100%.
    """
    for person in budget.people:
        _require_decimals(person.offset, "Offset")
    if sum((person.offset for person in budget.people), _ZERO) != _ZERO:
        raise ValidationError("Offsets must add up to 0%.")
    if not all(is_share_in_range(share) for share in result_shares(budget).values()):
        raise ValidationError("Offsets must keep every result between 0% and 100%.")


def validate_person(person: Person, budget: Budget) -> None:
    """
    Validate that the person links a HA person entity not used by another budget person.
    """
    if not person.entity_id.startswith(_PERSON_DOMAIN_PREFIX):
        raise ValidationError("Person must be a Home Assistant person entity.")
    if any(other.entity_id == person.entity_id and other.id != person.id for other in budget.people):
        raise ValidationError("This person is already part of the budget.")


def validate_person_removal(person: Person) -> None:
    """
    Validate that the person has no offset before removal.
    """
    if person.offset != _ZERO:
        raise ValidationError("Set the offset of this person to 0% before removing them.")


def validate_category_name(name: str) -> None:
    """
    Validate that the category name is not empty.
    """
    _require_text(name, "Category name")


def validate_category_removal(category: Category) -> None:
    """
    Validate that the category is not the built-in savings category.
    """
    if category.is_savings:
        raise ValidationError("The savings category cannot be deleted.")


def _validate_item_person(item: Item, budget: Budget) -> None:
    """
    Require an existing person for income and solo items and no person for shared items.
    """
    if not item.type.has_person:
        if item.person_id is not None:
            raise ValidationError("Shared expenses do not belong to a person.")
        return
    if item.person_id is None or budget.find_person(item.person_id) is None:
        raise ValidationError("Person is required.")


def _validate_item_category(item: Item, budget: Budget, previous: Item | None) -> None:
    """
    Require an existing category unless the stored item already had none.
    """
    if item.category_id is None:
        if previous is None or previous.category_id is not None:
            raise ValidationError("Category is required.")
        return
    if budget.find_category(item.category_id) is None:
        raise ValidationError("Category does not exist.")


def _require_text(value: str, label: str) -> None:
    """
    Require a value that is not empty or only whitespace.
    """
    if not value.strip():
        raise ValidationError(f"{label} is required.")


def _require_positive_amount(value: Decimal, label: str) -> None:
    """
    Require an amount greater than 0 with at most 2 decimals.
    """
    _require_decimals(value, label)
    if value <= _ZERO:
        raise ValidationError(f"{label} must be greater than 0.")


def _require_decimals(value: Decimal, label: str) -> None:
    """
    Require a finite value with at most 2 decimals.
    """
    if not value.is_finite() or value.normalize().as_tuple().exponent < -_MAX_DECIMALS:
        raise ValidationError(f"{label} must have at most {_MAX_DECIMALS} decimals.")
