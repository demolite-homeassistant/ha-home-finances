"""Behaviour tests for edit permissions."""

from __future__ import annotations

import unittest

from core.permissions import Viewer

from .builders import BudgetBuilder


class PermissionTests(unittest.TestCase):
    def setUp(self) -> None:
        budget = BudgetBuilder().person("a").person("b").income("a", "1").solo("b", "1").shared("1").build()
        self.budget = budget
        self.own, self.other, self.shared = budget.items

    def viewer(self, is_admin: bool, entity_id: str | None) -> Viewer:
        """
        Return the viewer for the given admin flag and HA person entity.
        """
        return Viewer.for_entity(self.budget, is_admin, entity_id)

    def test_admin_edits_everything(self) -> None:
        admin = self.viewer(True, None)
        self.assertTrue(admin.can_manage_setup)
        self.assertTrue(all(admin.can_edit_item(item) for item in self.budget.items))

    def test_linked_user_edits_own_and_shared_items(self) -> None:
        user = self.viewer(False, "person.a")
        self.assertEqual(user.person_id, "a")
        self.assertFalse(user.can_manage_setup)
        self.assertTrue(user.can_edit_item(self.own))
        self.assertTrue(user.can_edit_item(self.shared))
        self.assertFalse(user.can_edit_item(self.other))

    def test_unlinked_user_edits_nothing(self) -> None:
        for entity_id in (None, "person.unknown"):
            with self.subTest(entity_id=entity_id):
                user = self.viewer(False, entity_id)
                self.assertIsNone(user.person_id)
                self.assertFalse(any(user.can_edit_item(item) for item in self.budget.items))


if __name__ == "__main__":
    unittest.main()
