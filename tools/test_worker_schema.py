import pathlib
import sqlite3
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORKER = ROOT / "cloudflare" / "worker" / "src" / "index.js"
MIGRATIONS = ROOT / "cloudflare" / "worker" / "migrations"


class WorkerSchemaTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript((MIGRATIONS / "0001_init.sql").read_text(encoding="utf-8"))
        self.db.executescript((MIGRATIONS / "0002_seed_gallery.sql").read_text(encoding="utf-8"))

    def tearDown(self):
        self.db.close()

    def test_seed_preserves_existing_members_and_artworks(self):
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM members").fetchone()[0], 2)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM items").fetchone()[0], 17)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM items WHERE owner_key='roy'").fetchone()[0], 17)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM items WHERE legacy_media IS NOT NULL").fetchone()[0], 17)
        self.assertEqual(self.db.execute("SELECT github_id FROM members WHERE owner_key='roy'").fetchone()[0], "228278311")
        self.assertEqual(self.db.execute("SELECT github_id FROM members WHERE owner_key='nyck'").fetchone()[0], "352342935")

    def test_existing_member_avatar_is_preserved(self):
        row = self.db.execute("SELECT legacy_avatar FROM members WHERE owner_key='roy'").fetchone()
        self.assertEqual(row[0], "media/avatar-roy-1798204780785.jpg")

    def test_foreign_key_and_unique_identity_constraints(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO items(id,owner_key,prompt,created_at,sort_order) VALUES('bad','missing','x','2026-01-01',1)"
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO members(owner_key,github_id,github_login,display_name,created_at) VALUES('another','legacy:fung2222','other','Other','2026-01-01')"
            )

    def test_worker_has_required_security_controls(self):
        source = WORKER.read_text(encoding="utf-8")
        for fragment in [
            "musea_oauth_state", "SESSION_SECRET", "crypto.subtle.verify",
            "github_id", "owner_key", "MAX_IMAGE_BYTES", "MAX_PROMPT",
            "只可以管理自己的作品", "withCors", "/api/avatar", "/api/order", "syncStaticGallery", "STATIC_GALLERY_URL",
        ]:
            self.assertIn(fragment, source)
        self.assertNotIn('access-control-allow-origin": "*"', source)
        self.assertNotIn("lower(github_login)", source)
        self.assertNotIn("github_pat_", source.lower())


if __name__ == "__main__":
    unittest.main()
