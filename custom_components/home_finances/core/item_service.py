"""Create, update and delete budget items with permission checks."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from .errors import ForbiddenError, ValidationError
from .models import Divider, Item, ItemType
from .permissions import Viewer
from .service_base import ServiceBase
from .validation import validate_item


@dataclass(frozen=True)
class ItemDraft:
    type: ItemType
    name: str
    amount: Decimal
    divider: Divider
    category_id: str | None = None
    person_id: str | None = None
    note: str = ""

    def to_item(self, item_id: str) -> Item:
        """
        Create an item with the given id and trimmed texts.
        """
        return Item(
            id=item_id,
            type=self.type,
            name=self.name.strip(),
            amount=self.amount,
            divider=self.divider,
            category_id=self.category_id,
            person_id=self.person_id,
            note=self.note.strip(),
        )


class ItemService(ServiceBase):
    async def async_create_item(self, viewer: Viewer, draft: ItemDraft) -> Item:
        """
        Create an item the viewer is allowed to edit.
        """
        item = draft.to_item(self._new_id())
        validate_item(item, self.budget)
        _require_permission(viewer, item)
        self.budget.items.append(item)
        await self._repository.async_save()
        return item

    async def async_update_item(self, viewer: Viewer, item_id: str, draft: ItemDraft) -> Item:
        """
        Replace an item, keeping its type, when the viewer may edit the old and the new version.
        """
        stored = self._get_item(item_id)
        _require_permission(viewer, stored)
        if draft.type is not stored.type:
            raise ValidationError("The type of an item cannot be changed.")
        item = draft.to_item(item_id)
        validate_item(item, self.budget, previous=stored)
        _require_permission(viewer, item)
        items = self.budget.items
        items[items.index(stored)] = item
        await self._repository.async_save()
        return item

    async def async_delete_item(self, viewer: Viewer, item_id: str) -> None:
        """
        Delete an item the viewer is allowed to edit.
        """
        item = self._get_item(item_id)
        _require_permission(viewer, item)
        self.budget.items.remove(item)
        await self._repository.async_save()


def _require_permission(viewer: Viewer, item: Item) -> None:
    """
    Raise when the viewer may not edit the item.
    """
    if not viewer.can_edit_item(item):
        raise ForbiddenError("You are not allowed to edit this item.")
