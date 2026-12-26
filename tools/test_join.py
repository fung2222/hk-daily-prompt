#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for MUSEA self-service membership creation."""
import unittest

from join import make_owner_key, process_application


class JoinTests(unittest.TestCase):
    def setUp(self):
        self.gallery = {
            "members": {
                "roy": {"name": "Roy", "github": "fung2222"},
                "nyck": {"name": "Nyck", "github": "Nyckccs"},
            },
            "items": [{"id": "roy-01", "owner": "roy"}],
        }

    def test_issue_author_is_identity_and_owner_key_is_generated(self):
        action, key = process_application(
            self.gallery, "NewFriend", "### 顯示名稱 / Display name (optional)\n\n阿明"
        )
        self.assertEqual("add", action)
        self.assertEqual("newfriend", key)
        self.assertEqual({"name": "阿明", "github": "NewFriend"}, self.gallery["members"][key])

    def test_blank_display_name_falls_back_to_github_login(self):
        action, key = process_application(self.gallery, "NewFriend", "")
        self.assertEqual("add", action)
        self.assertEqual("NewFriend", self.gallery["members"][key]["name"])

    def test_existing_account_is_not_renamed_or_duplicated(self):
        before = {k: dict(v) for k, v in self.gallery["members"].items()}
        action, key = process_application(self.gallery, "NYCKCCS", "### Display name\n\nNew Name")
        self.assertEqual(("already", "nyck"), (action, key))
        self.assertEqual(before, self.gallery["members"])

    def test_collision_gets_unique_suffix(self):
        self.gallery["members"]["newfriend"] = {"name": "Other", "github": "other"}
        action, key = process_application(self.gallery, "NewFriend", "")
        self.assertEqual("add", action)
        self.assertEqual("newfriend-2", key)

    def test_owner_key_comparison_is_case_insensitive(self):
        self.gallery["members"]["ABC"] = {"name": "Legacy", "github": "legacy"}
        self.assertEqual("abc-2", make_owner_key("ABC", self.gallery["members"]))

    def test_display_name_removes_markup_and_control_characters(self):
        action, key = process_application(
            self.gallery, "NewFriend", "### Display name\n\n<Admin>\nName"
        )
        self.assertEqual("add", action)
        self.assertEqual("Admin Name", self.gallery["members"][key]["name"])

    def test_long_github_login_gets_bounded_collision_resistant_key(self):
        key = make_owner_key("averyverylonggithubusername", self.gallery["members"])
        self.assertLessEqual(len(key), 20)
        self.assertRegex(key, r"^[a-z0-9][a-z0-9_-]{1,19}$")
        self.assertNotEqual("averyverylonggithub", key)

    def test_invalid_author_is_rejected(self):
        with self.assertRaises(ValueError):
            process_application(self.gallery, "not a login", "")

    def test_oversized_issue_body_is_rejected(self):
        with self.assertRaises(ValueError):
            process_application(self.gallery, "NewFriend", "x" * 10001)


if __name__ == "__main__":
    unittest.main()
