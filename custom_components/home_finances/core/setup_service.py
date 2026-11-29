"""Admin setup of people, categories and settings."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from .errors import NotFoundError
from .models import Category, Person, Settings
from .service_base import ServiceBase
from .validation import (
    validate_category_name,
    validate_category_removal,
    validate_offsets,
    validate_person,
    validate_person_removal,
    validate_rounding_step,
)


class SetupService(ServiceBase):
    async def async_add_person(self, entity_id: str) -> Person:
        """
        Add a budget person linked to the HA person entity.
        """
        person = Person(self._new_id(), entity_id)
        validate_person(person, self.budget)
        self.budget.people.append(person)
        await self._repository.async_save()
        return person

    async def async_remove_person(self, person_id: str) -> None:
        """
        Remove a person with zero offset together with their income and solo items.
        """
        person = self._get_person(person_id)
        validate_person_removal(person)
        self.budget.people.remove(person)
        self.budget.items[:] = [item for item in self.budget.items if item.person_id != person_id]
        await self._repository.async_save()

    async def async_create_category(self, name: str) -> Category:
        """
        Create a category with a trimmed name.
        """
        validate_category_name(name)
        category = Category(self._new_id(), name.strip())
        self.budget.categories.append(category)
        await self._repository.async_save()
        return category

    async def async_rename_category(self, category_id: str, name: str) -> Category:
        """
        Rename a category, including the built-in savings category.
        """
        category = self._get_category(category_id)
        validate_category_name(name)
        category.name = name.strip()
        await self._repository.async_save()
        return category

    async def async_delete_category(self, category_id: str) -> int:
        """
        Delete a category, clear it from its items and return the number of affected items.
        """
        category = self._get_category(category_id)
        validate_category_removal(category)
        affected = [item for item in self.budget.items if item.category_id == category_id]
        for item in affected:
            item.category_id = None
        self.budget.categories.remove(category)
        await self._repository.async_save()
        return len(affected)

    async def async_update_settings(self, rounding_step: Decimal, offsets: dict[str, Decimal]) -> None:
        """
        Update the rounding step and the offsets of the given people together.
        """
        validate_rounding_step(rounding_step)
        people = [self._with_offset(person, offsets) for person in self.budget.people]
        unknown = offsets.keys() - {person.id for person in people}
        if unknown:
            raise NotFoundError("Person not found.")
        validate_offsets(replace(self.budget, people=people))
        self.budget.people[:] = people
        self.budget.settings = Settings(rounding_step)
        await self._repository.async_save()

    @staticmethod
    def _with_offset(person: Person, offsets: dict[str, Decimal]) -> Person:
        """
        Return a copy of the person with the new offset, or the person when none is given.
        """
        if person.id not in offsets:
            return person
        return replace(person, offset=offsets[person.id])
