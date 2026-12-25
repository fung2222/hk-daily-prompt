#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for non-host MUSEA gallery permissions."""
import unittest

from guard import item_change_errors, members_avatar_only


class GuardOwnershipTests(unittest.TestCase):
    def test_member_cannot_take_over_another_owners_item(self):
        old = [{"id": "roy-01", "owner": "roy", "prompt": "old"}]
        new = [{"id": "roy-01", "owner": "friend", "prompt": "stolen"}]
        errors = item_change_errors("friend-login", "friend", old, new)
        self.assertTrue(any("原屬於 roy" in error for error in errors))

    def test_member_can_edit_own_item(self):
        old = [{"id": "friend-01", "owner": "friend", "prompt": "old"}]
        new = [{"id": "friend-01", "owner": "friend", "prompt": "new"}]
        self.assertEqual([], item_change_errors("friend-login", "friend", old, new))

    def test_member_cannot_transfer_own_item_to_another_owner(self):
        old = [{"id": "friend-01", "owner": "friend", "prompt": "old"}]
        new = [{"id": "friend-01", "owner": "roy", "prompt": "new"}]
        self.assertTrue(item_change_errors("friend-login", "friend", old, new))

    def test_member_can_add_own_item(self):
        new = [{"id": "friend-01", "owner": "friend", "prompt": "new"}]
        self.assertEqual([], item_change_errors("friend-login", "friend", [], new))

    def test_unregistered_actor_cannot_add_item(self):
        new = [{"id": "unknown-01", "owner": "unknown", "prompt": "new"}]
        self.assertTrue(item_change_errors("unknown-login", None, [], new))

    def test_member_cannot_delete_another_owners_item(self):
        old = [{"id": "roy-01", "owner": "roy", "prompt": "old"}]
        self.assertTrue(item_change_errors("friend-login", "friend", old, []))


class GuardMemberTests(unittest.TestCase):
    def setUp(self):
        self.old = {
            "friend": {"name": "Friend", "github": "friend-login", "avatar": "media/avatar-friend.jpg", "model": "Claude"},
            "roy": {"name": "Roy", "github": "fung2222"},
        }

    def test_member_can_change_only_own_avatar(self):
        new = {key: dict(value) for key, value in self.old.items()}
        new["friend"]["avatar"] = "media/avatar-friend-123.jpg"
        self.assertTrue(members_avatar_only(self.old, new, "friend"))

    def test_member_cannot_change_own_model(self):
        new = {key: dict(value) for key, value in self.old.items()}
        new["friend"]["model"] = "Other model"
        self.assertFalse(members_avatar_only(self.old, new, "friend"))

    def test_member_cannot_change_another_avatar(self):
        new = {key: dict(value) for key, value in self.old.items()}
        new["roy"]["avatar"] = "media/avatar-friend.jpg"
        self.assertFalse(members_avatar_only(self.old, new, "friend"))

    def test_member_cannot_add_member(self):
        new = {key: dict(value) for key, value in self.old.items()}
        new["intruder"] = {"name": "Intruder"}
        self.assertFalse(members_avatar_only(self.old, new, "friend"))


if __name__ == "__main__":
    unittest.main()
