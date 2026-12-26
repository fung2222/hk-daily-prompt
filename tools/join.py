#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUSEA Gallery self-service join processor.

The GitHub issue author is the identity source. Applicants only need a GitHub
account and may optionally provide a display name. Owner keys are generated
from the authenticated GitHub login and collision-safe.
"""
import hashlib
import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{1,19}$")
GH_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
MAX_BODY = 10000


def parse_sections(body):
    """GitHub issue form body -> {heading: value}."""
    out, key, buf = {}, None, []
    for line in (body or "").splitlines():
        if line.startswith("### "):
            if key is not None:
                out[key] = "\n".join(buf).strip()
            key, buf = line[4:].strip(), []
        elif key is not None:
            buf.append(line)
    if key is not None:
        out[key] = "\n".join(buf).strip()
    return out


def pick(sec, *names):
    for name in names:
        for heading, value in sec.items():
            if name.casefold() in heading.casefold():
                return value.strip()
    return ""


def clean_display_name(value):
    value = re.sub(r"[\\r\\n\\t]+", " ", str(value or ""))
    value = re.sub(r"[\\x00-\\x08\\x0b\\x0c\\x0e-\\x1f\\x7f<>&\\"'\\x60\\\\]", "", value)
    return " ".join(value.split())[:20]


def make_owner_key(login, members):
    """Create a stable, unique 2-20 character owner key from a GitHub login."""
    used = {str(key).casefold() for key in members}
    normalized = re.sub(r"[^a-z0-9_-]", "-", login.lower()).strip("-_")
    if len(normalized) < 2:
        normalized = "u-" + normalized
    if len(normalized) > 20:
        digest = hashlib.sha256(login.casefold().encode("utf-8")).hexdigest()[:6]
        base = normalized[:13].rstrip("-_") + "-" + digest
    else:
        base = normalized
    base = base[:20].rstrip("-_") or "user"
    candidate = base
    suffix = 2
    while candidate.casefold() in used:
        tail = "-" + str(suffix)
        candidate = base[:20 - len(tail)].rstrip("-_") + tail
        suffix += 1
    if not KEY_RE.fullmatch(candidate):
        raise ValueError("系統未能產生有效會員代號，請聯絡主持。")
    return candidate


def process_application(gallery, author, body):
    """Return (action, key); mutate gallery only for a genuinely new member."""
    author = str(author or "").strip()
    body = str(body or "")
    if len(body) > MAX_BODY:
        raise ValueError("申請內容太長，請重新提交簡短申請。")
    if not GH_RE.fullmatch(author):
        raise ValueError("無法確認你的 GitHub 帳號，請先登入 GitHub 再提交。")

    members = gallery.setdefault("members", {})
    if not isinstance(members, dict):
        raise ValueError("會員資料格式有問題，請聯絡主持。")

    for key, member in members.items():
        if isinstance(member, dict) and str(member.get("github") or "").casefold() == author.casefold():
            return "already", str(key)

    sections = parse_sections(body)
    raw_name = pick(sections, "顯示名稱", "Display name")
    display_name = clean_display_name(raw_name) or author[:20]
    key = make_owner_key(author, members)
    members[key] = {"name": display_name, "github": author}
    gallery["members"] = members
    return "add", key


def atomic_write(path, data):
    directory = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(prefix=".gallery-join-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def main():
    body = os.environ.get("ISSUE_BODY", "")
    author = os.environ.get("ISSUE_AUTHOR", "")
    path = os.path.join(ROOT, "data", "gallery.json")
    try:
        with open(path, encoding="utf-8") as handle:
            gallery = json.load(handle)
        action, key = process_application(gallery, author, body)
        if action == "add":
            atomic_write(path, gallery)
            print(f"JOINED {key} ↔ {author}")
        else:
            print(f"ALREADY_MEMBER {key} ↔ {author}")
        print(f"MEMBER_KEY={key}")
        print(f"MEMBER_ACTION={action}")
        return 0
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"FAIL {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
