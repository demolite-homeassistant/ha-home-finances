"""Behaviour tests for creating, updating and deleting items."""

from __future__ import annotations

import unittest
from dataclasses import replace
from decimal import Decimal

from core.errors import ForbiddenError, NotFoundError, ValidationError
from core.item_service import ItemDraft, ItemService
from core.models import Divider, ItemType
from core.permissions import Viewer

from .builders import OTHER_CATEGORY_ID, BudgetBuilder
from .fakes import FakeBudgetRepository, SequentialIds

D = Decimal
ADMIN = Viewer(True)
USER_A = Viewer(False, "a")
UNLINKED = Viewer(False)


def draft(item_type: ItemType = ItemType.SOLO, person_id: str | None = "a", **changes) -> ItemDraft:
    """
    Return a valid monthly draft with the given changes.
    """
    base = ItemDraft(item_type, " Gym ", D("30"), Divider.MONTHLY, OTHER_CATEGORY_ID, person_id, " note ")
    return replace(base, **changes)


class ItemServiceTestCase(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        budget = BudgetBuilder().person("a").person("b").solo("a", "10").solo("b", "20").shared("100").build()
        self.repository = FakeBudgetRepository(budget)
        self.service = ItemService(self.repository, SequentialIds())
        self.own_id, self.other_id, self.shared_id = (item.id for item in budget.items)

    @property
    def budget(self):
        return self.repository.budget


class CreateTests(ItemServiceTestCase):
    async def test_create_trims_texts_and_saves(self) -> None:
        item = await self.service.async_create_item(USER_A, draft())
        self.assertEqual((item.id, item.name, item.note), ("id1", "Gym", "note"))
        self.assertIn(item, self.budget.items)
        self.assertEqual(self.repository.save_count, 1)

    async def test_user_creates_shared_expense(self) -> None:
        item = await self.service.async_create_item(USER_A, draft(ItemType.SHARED, None))
        self.assertIsNone(item.person_id)

    async def test_user_cannot_create_for_other_person(self) -> None:
        with self.assertRaises(ForbiddenError):
            await self.service.async_create_item(USER_A, draft(person_id="b"))
        self.assertEqual(self.repository.save_count, 0)

    async def test_admin_creates_for_anyone(self) -> None:
        await self.service.async_create_item(ADMIN, draft(person_id="b"))

    async def test_unlinked_user_cannot_create(self) -> None:
        with self.assertRaises(ForbiddenError):
            await self.service.async_create_item(UNLINKED, draft(ItemType.SHARED, None))

    async def test_invalid_draft_is_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            await self.service.async_create_item(ADMIN, draft(amount=D(0)))


class UpdateTests(ItemServiceTestCase):
    async def test_update_replaces_fields(self) -> None:
        item = await self.service.async_update_item(USER_A, self.own_id, draft(amount=D("12.5")))
        self.assertEqual(self.budget.find_item(self.own_id), item)
        self.assertEqual(item.amount, D("12.5"))

    async def test_user_cannot_edit_other_persons_item(self) -> None:
        with self.assertRaises(ForbiddenError):
            await self.service.async_update_item(USER_A, self.other_id, draft(person_id="b"))

    async def test_user_cannot_move_own_item_to_other_person(self) -> None:
        with self.assertRaises(ForbiddenError):
            await self.service.async_update_item(USER_A, self.own_id, draft(person_id="b"))
        self.assertEqual(self.budget.find_item(self.own_id).person_id, "a")

    async def test_user_edits_shared_expense(self) -> None:
        await self.service.async_update_item(USER_A, self.shared_id, draft(ItemType.SHARED, None))

    async def test_type_cannot_change(self) -> None:
        with self.assertRaises(ValidationError):
            await self.service.async_update_item(ADMIN, self.own_id, draft(ItemType.INCOME))

    async def test_uncategorized_item_may_stay_uncategorized(self) -> None:
        self.budget.find_item(self.own_id).category_id = None
        item = await self.service.async_update_item(USER_A, self.own_id, draft(category_id=None))
        self.assertIsNone(item.category_id)

    async def test_unknown_item(self) -> None:
        with self.assertRaises(NotFoundError):
            await self.service.async_update_item(ADMIN, "x", draft())


class DeleteTests(ItemServiceTestCase):
    async def test_delete_own_item(self) -> None:
        await self.service.async_delete_item(USER_A, self.own_id)
        self.assertIsNone(self.budget.find_item(self.own_id))
        self.assertEqual(self.repository.save_count, 1)

    async def test_user_cannot_delete_other_persons_item(self) -> None:
        with self.assertRaises(ForbiddenError):
            await self.service.async_delete_item(USER_A, self.other_id)
        self.assertIsNotNone(self.budget.find_item(self.other_id))

    async def test_unlinked_user_cannot_delete(self) -> None:
        with self.assertRaises(ForbiddenError):
            await self.service.async_delete_item(UNLINKED, self.shared_id)


if __name__ == "__main__":
    unittest.main()
