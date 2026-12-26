CREATE TABLE IF NOT EXISTS members (
  owner_key TEXT PRIMARY KEY,
  github_id TEXT NOT NULL UNIQUE,
  github_login TEXT NOT NULL UNIQUE,
  display_name TEXT NOT NULL,
  created_at TEXT NOT NULL,
  avatar_key TEXT,
  legacy_avatar TEXT
);
CREATE TABLE IF NOT EXISTS items (
  id TEXT PRIMARY KEY,
  owner_key TEXT NOT NULL REFERENCES members(owner_key),
  prompt TEXT NOT NULL,
  model TEXT,
  created_at TEXT NOT NULL,
  sort_order INTEGER NOT NULL DEFAULT 0,
  object_key TEXT,
  legacy_media TEXT,
  deleted_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_items_owner_order ON items(owner_key, deleted_at, sort_order);
CREATE INDEX IF NOT EXISTS idx_items_created ON items(created_at);
