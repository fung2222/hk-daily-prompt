#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUSEA 畫廊 — 處理「申請加入」issue。

由 .github/workflows/join.yml 呼叫：
	ISSUE_BODY=<...> python3 tools/join.py

會將新成員加入 data/gallery.json 嘅 members（key → {name, github}）。
成功 exit 0，失敗 exit 1（會列印原因）。
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{1,19}$")     # 2–20 字，細楷／數字／- _
GH_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")


def parse_sections(body):
    """GitHub issue form body → {標題: 內容}。"""
    out, key, buf = {}, None, []
    for line in (body or "").splitlines():
        if line.startswith("### "):
            if key:
                out[key] = "\n".join(buf).strip()
            key, buf = line[4:].strip(), []
        elif key is not None:
            buf.append(line)
    if key:
        out[key] = "\n".join(buf).strip()
    return out


def pick(sec, *names):
    for n in names:
        for k, v in sec.items():
            if n in k:
                return v.strip()
    return ""


def main():
    body = os.environ.get("ISSUE_BODY", "")
    sec = parse_sections(body)
    author = os.environ.get("ISSUE_AUTHOR", "").strip()
    login = pick(sec, "GitHub 登入名", "GitHub login", "GitHub") or author
    key = pick(sec, "owner key", "key").lower()
    raw_name = pick(sec, "顯示名", "display name", "Display name")
    name = re.sub(r"[<>&\"'`\\]", "", raw_name).strip()[:20] if raw_name else ""

    if not GH_RE.match(login):
        print(f"FAIL GitHub 登入名唔啱：{login!r}")
        return 1

    if author and author.lower() != login.lower():
        print(f"FAIL 你填嘅 GitHub 登入名（{login}）同開 issue 嗰個帳號（{author}）唔同 —— "
              f"請用你自己嘅 GitHub 帳號開申請，再填返同一個名")
        return 1
    if not KEY_RE.match(key):
        print(f"FAIL owner key 要 2–20 字細楷英文字母／數字／- _：{key!r}")
        return 1

    path = os.path.join(ROOT, "data", "gallery.json")
    with open(path, encoding="utf-8") as f:
        gal = json.load(f)

    members = gal.setdefault("members", {})

    # 已經係成員？→ 當係改名（更新顯示名），唔好報錯
    existing = None
    for k, v in members.items():
        if str(v.get("github") or "").lower() == login.lower():
            existing = k
            break
    if existing:
        if name and name != members[existing].get("name"):
            members[existing]["name"] = name
        with open(path, "w", encoding="utf-8") as f:
            json.dump(gal, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"UPDATED {existing} ↔ {login}（顯示名：{members[existing].get('name')}）")
        print(f"MEMBER_KEY={existing}")
        print("MEMBER_ACTION=update")
        return 0

    if key in members:
        print(f"FAIL owner key {key!r} 已經有人用")
        return 1

    members[key] = {"name": (name or login)[:20], "github": login}
    gal["members"] = members
    with open(path, "w", encoding="utf-8") as f:
        json.dump(gal, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"JOINED {key} ↔ {login}（{name[:20]}）")
    print(f"MEMBER_KEY={key}")
    print("MEMBER_ACTION=add")
    return 0


if __name__ == "__main__":
    sys.exit(main())
