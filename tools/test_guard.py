#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for non-host MUSEA gallery permissions."""
import unittest

from guard import is_protected, item_change_errors, item_media_errors, join_bot_change_errors, members_avatar_only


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

    def test_member_cannot_reference_another_owners_media(self):
        old = []
        new = [{
            "id": "friend-20261226-01",
            "owner": "friend",
            "media": "media/roy-20261225-01.jpg",
        }]
        errors = item_media_errors(old, new, "friend-login", "friend")
        self.assertTrue(errors)
        self.assertIn("media/friend-20261226-01.jpg", errors[0])

    def test_member_must_use_media_derived_from_own_item_id(self):
        new = [{
            "id": "friend-20261226-01",
            "owner": "friend",
            "media": "media/friend-20261226-02.jpg",
        }]
        self.assertTrue(item_media_errors([], new, "friend-login", "friend"))

    def test_member_can_reference_own_id_derived_media(self):
        new = [{
            "id": "friend-20261226-01",
            "owner": "friend",
            "media": "media/friend-20261226-01.jpg",
        }]
        self.assertEqual([], item_media_errors([], new, "friend-login", "friend"))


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




class JoinBotGuardTests(unittest.TestCase):
    def setUp(self):
        self.old = {
            "members": {"roy": {"name": "Roy", "github": "fung2222"}},
            "items": [{"id": "roy-01", "owner": "roy"}],
        }
        self.new = {
            "members": {
                "roy": {"name": "Roy", "github": "fung2222"},
                "friend": {"name": "Friend", "github": "friend-login"},
            },
            "items": [{"id": "roy-01", "owner": "roy"}],
        }

    def test_join_bot_can_add_exactly_one_new_member(self):
        self.assertEqual([], join_bot_change_errors(["data/gallery.json"], self.old, self.new))

    def test_join_bot_cannot_change_existing_member(self):
        bad = {
            "members": {
                "roy": {"name": "Changed", "github": "fung2222"},
                "friend": {"name": "Friend", "github": "friend-login"},
            },
            "items": [{"id": "roy-01", "owner": "roy"}],
        }
        self.assertTrue(join_bot_change_errors(["data/gallery.json"], self.old, bad))

    def test_join_bot_cannot_change_artworks(self):
        bad = dict(self.new)
        bad["items"] = [{"id": "roy-01", "owner": "friend"}]
        self.assertTrue(join_bot_change_errors(["data/gallery.json"], self.old, bad))

    def test_join_bot_cannot_change_other_files(self):
        self.assertTrue(join_bot_change_errors(["data/gallery.json", "README.md"], self.old, self.new))

    def test_join_bot_cannot_add_multiple_members(self):
        bad = {
            "members": dict(self.new["members"], other={"name": "Other", "github": "other"}),
            "items": self.new["items"],
        }
        self.assertTrue(join_bot_change_errors(["data/gallery.json"], self.old, bad))


class ProtectedBackendPathsTests(unittest.TestCase):
    """雲端後台程式同 API 設定只可由主持改（GPT 審核 P1）。"""

    def test_worker_backend_is_protected(self):
        self.assertTrue(is_protected("cloudflare/worker/src/index.js"))
        self.assertTrue(is_protected("cloudflare/worker/wrangler.toml"))
        self.assertTrue(is_protected("cloudflare/worker/migrations/0003_oauth_states.sql"))
        self.assertTrue(is_protected("data/backend.json"))

    def test_assetsignore_is_protected(self):
        self.assertTrue(is_protected(".assetsignore"))

    def test_member_data_stays_editable(self):
        self.assertFalse(is_protected("data/gallery.json"))
        self.assertFalse(is_protected("media/roy-20261226-01.jpg"))


if __name__ == "__main__":
    unittest.main()
