"""Behaviour tests for the admin setup of people, categories and settings."""

from __future__ import annotations

import unittest
from decimal import Decimal

from core.errors import NotFoundError, ValidationError
from core.models import SAVINGS_CATEGORY_ID
from core.setup_service import SetupService

from .builders import OTHER_CATEGORY_ID, BudgetBuilder
from .fakes import FakeBudgetRepository, SequentialIds

D = Decimal


class SetupServiceTestCase(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        builder = BudgetBuilder().person("a").person("b").income("a", "1000").income("b", "1000")
        self.repository = FakeBudgetRepository(builder.solo("a", "50").shared("300").build())
        self.service = SetupService(self.repository, SequentialIds())

    @property
    def budget(self):
        return self.repository.budget


class PeopleTests(SetupServiceTestCase):
    async def test_add_person(self) -> None:
        person = await self.service.async_add_person("person.c")
        self.assertEqual((person.id, person.entity_id, person.offset), ("id1", "person.c", D(0)))
        self.assertIn(person, self.budget.people)
        self.assertEqual(self.repository.save_count, 1)

    async def test_add_same_entity_twice_is_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            await self.service.async_add_person("person.a")
        self.assertEqual(self.repository.save_count, 0)

    async def test_remove_person_removes_their_items_only(self) -> None:
        await self.service.async_remove_person("a")
        self.assertIsNone(self.budget.find_person("a"))
        self.assertEqual([item.person_id for item in self.budget.items], ["b", None])

    async def test_remove_person_with_offset_is_rejected(self) -> None:
        await self.service.async_update_settings(D(0), {"a": D(5), "b": D(-5)})
        with self.assertRaises(ValidationError):
            await self.service.async_remove_person("a")
        self.assertIsNotNone(self.budget.find_person("a"))

    async def test_remove_unknown_person(self) -> None:
        with self.assertRaises(NotFoundError):
            await self.service.async_remove_person("x")


class CategoryTests(SetupServiceTestCase):
    async def test_create_category_trims_name(self) -> None:
        category = await self.service.async_create_category("  Food ")
        self.assertEqual((category.id, category.name), ("id1", "Food"))
        self.assertIn(category, self.budget.categories)

    async def test_rename_savings_category(self) -> None:
        await self.service.async_rename_category(SAVINGS_CATEGORY_ID, "Sparen")
        self.assertEqual(self.budget.find_category(SAVINGS_CATEGORY_ID).name, "Sparen")

    async def test_rename_to_empty_is_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            await self.service.async_rename_category(OTHER_CATEGORY_ID, " ")

    async def test_delete_category_keeps_items_without_category(self) -> None:
        affected = await self.service.async_delete_category(OTHER_CATEGORY_ID)
        self.assertEqual(affected, 4)
        self.assertEqual(len(self.budget.items), 4)
        self.assertTrue(all(item.category_id is None for item in self.budget.items))
        self.assertIsNone(self.budget.find_category(OTHER_CATEGORY_ID))

    async def test_delete_savings_category_is_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            await self.service.async_delete_category(SAVINGS_CATEGORY_ID)

    async def test_delete_unknown_category(self) -> None:
        with self.assertRaises(NotFoundError):
            await self.service.async_delete_category("x")


class SettingsTests(SetupServiceTestCase):
    async def test_update_rounding_and_offsets(self) -> None:
        await self.service.async_update_settings(D(50), {"a": D("2.5"), "b": D("-2.5")})
        self.assertEqual(self.budget.settings.rounding_step, D(50))
        self.assertEqual([person.offset for person in self.budget.people], [D("2.5"), D("-2.5")])
        self.assertEqual(self.repository.save_count, 1)

    async def test_missing_offsets_keep_their_value(self) -> None:
        await self.service.async_update_settings(D(10), {})
        self.assertEqual(self.budget.settings.rounding_step, D(10))

    async def test_invalid_offsets_change_nothing(self) -> None:
        with self.assertRaises(ValidationError):
            await self.service.async_update_settings(D(50), {"a": D(5)})
        self.assertEqual(self.budget.settings.rounding_step, D(0))
        self.assertEqual(self.budget.find_person("a").offset, D(0))
        self.assertEqual(self.repository.save_count, 0)

    async def test_invalid_rounding_step(self) -> None:
        with self.assertRaises(ValidationError):
            await self.service.async_update_settings(D(-1), {})

    async def test_unknown_person_offset(self) -> None:
        with self.assertRaises(NotFoundError):
            await self.service.async_update_settings(D(0), {"x": D(0)})


if __name__ == "__main__":
    unittest.main()
