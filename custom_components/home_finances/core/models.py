"""Domain models for Home Finances."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import StrEnum
from typing import Any

SAVINGS_CATEGORY_ID = "savings"
SAVINGS_CATEGORY_DEFAULT_NAME = "Savings"

_ZERO = Decimal(0)


class Divider(StrEnum):
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    BI_MONTHLY = "bi_monthly"
    QUARTERLY = "quarterly"
    HALF_YEARLY = "half_yearly"
    YEARLY = "yearly"

    def to_monthly(self, amount: Decimal) -> Decimal:
        """
        Convert an amount paid once per divider period into its exact monthly amount.
        """
        numerator, denominator = _MONTHLY_FACTORS[self]
        return amount * numerator / denominator


_MONTHLY_FACTORS: dict[Divider, tuple[int, int]] = {
    Divider.WEEKLY: (52, 12),
    Divider.MONTHLY: (1, 1),
    Divider.BI_MONTHLY: (1, 2),
    Divider.QUARTERLY: (1, 3),
    Divider.HALF_YEARLY: (1, 6),
    Divider.YEARLY: (1, 12),
}


class ItemType(StrEnum):
    INCOME = "income"
    SOLO = "solo"
    SHARED = "shared"

    @property
    def has_person(self) -> bool:
        return self is not ItemType.SHARED


@dataclass
class Person:
    id: str
    entity_id: str
    offset: Decimal = _ZERO

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize the person for storage.
        """
        return {"id": self.id, "entity_id": self.entity_id, "offset": str(self.offset)}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Person:
        """
        Create a person from stored data.
        """
        return cls(data["id"], data["entity_id"], Decimal(data.get("offset", "0")))


@dataclass
class Category:
    id: str
    name: str

    @property
    def is_savings(self) -> bool:
        return self.id == SAVINGS_CATEGORY_ID

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize the category for storage.
        """
        return {"id": self.id, "name": self.name}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Category:
        """
        Create a category from stored data.
        """
        return cls(data["id"], data["name"])


@dataclass
class Item:
    id: str
    type: ItemType
    name: str
    amount: Decimal
    divider: Divider
    category_id: str | None = None
    person_id: str | None = None
    note: str = ""

    @property
    def monthly_amount(self) -> Decimal:
        return self.divider.to_monthly(self.amount)

    @property
    def is_savings(self) -> bool:
        return self.category_id == SAVINGS_CATEGORY_ID

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize the item for storage.
        """
        return {
            "id": self.id,
            "type": self.type.value,
            "name": self.name,
            "amount": str(self.amount),
            "divider": self.divider.value,
            "category_id": self.category_id,
            "person_id": self.person_id,
            "note": self.note,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Item:
        """
        Create an item from stored data.
        """
        return cls(
            id=data["id"],
            type=ItemType(data["type"]),
            name=data["name"],
            amount=Decimal(data["amount"]),
            divider=Divider(data["divider"]),
            category_id=data.get("category_id"),
            person_id=data.get("person_id"),
            note=data.get("note", ""),
        )


@dataclass
class Settings:
    rounding_step: Decimal = _ZERO

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize the settings for storage.
        """
        return {"rounding_step": str(self.rounding_step)}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Settings:
        """
        Create settings from stored data.
        """
        return cls(Decimal(data.get("rounding_step", "0")))


@dataclass
class Budget:
    people: list[Person] = field(default_factory=list)
    categories: list[Category] = field(default_factory=list)
    items: list[Item] = field(default_factory=list)
    settings: Settings = field(default_factory=Settings)

    def __post_init__(self) -> None:
        self._ensure_savings_category()

    def find_person(self, person_id: str) -> Person | None:
        """
        Return the person with the given id or None.
        """
        return next((person for person in self.people if person.id == person_id), None)

    def find_category(self, category_id: str) -> Category | None:
        """
        Return the category with the given id or None.
        """
        return next((category for category in self.categories if category.id == category_id), None)

    def find_item(self, item_id: str) -> Item | None:
        """
        Return the item with the given id or None.
        """
        return next((item for item in self.items if item.id == item_id), None)

    def items_of(self, item_type: ItemType, person_id: str | None = None) -> list[Item]:
        """
        Return all items of a type, limited to one person when a person id is given.
        """
        return [
            item
            for item in self.items
            if item.type is item_type and (person_id is None or item.person_id == person_id)
        ]

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize the whole budget for storage.
        """
        return {
            "people": [person.to_dict() for person in self.people],
            "categories": [category.to_dict() for category in self.categories],
            "items": [item.to_dict() for item in self.items],
            "settings": self.settings.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Budget:
        """
        Create a budget from stored data, adding the savings category when missing.
        """
        return cls(
            people=[Person.from_dict(item) for item in data.get("people", [])],
            categories=[Category.from_dict(item) for item in data.get("categories", [])],
            items=[Item.from_dict(item) for item in data.get("items", [])],
            settings=Settings.from_dict(data.get("settings", {})),
        )

    def _ensure_savings_category(self) -> None:
        """
        Add the built-in savings category when it is missing.
        """
        if self.find_category(SAVINGS_CATEGORY_ID) is None:
            self.categories.insert(0, Category(SAVINGS_CATEGORY_ID, SAVINGS_CATEGORY_DEFAULT_NAME))
