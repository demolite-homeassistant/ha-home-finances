"""Edit permissions of a panel viewer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .models import Budget, Item, ItemType


@dataclass(frozen=True)
class Viewer:
    is_admin: bool
    person_id: str | None = None

    @property
    def can_manage_setup(self) -> bool:
        return self.is_admin

    def can_edit_item(self, item: Item) -> bool:
        """
        Return whether the viewer may create, change or delete the item.
        """
        if self.is_admin:
            return True
        if self.person_id is None:
            return False
        return item.type is ItemType.SHARED or item.person_id == self.person_id

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize the viewer for the panel.
        """
        return {"is_admin": self.is_admin, "person_id": self.person_id}

    @classmethod
    def for_entity(cls, budget: Budget, is_admin: bool, entity_id: str | None) -> Viewer:
        """
        Create a viewer linked to the budget person of the given HA person entity.
        """
        person = next((person for person in budget.people if person.entity_id == entity_id), None)
        return cls(is_admin, person.id if person else None)
