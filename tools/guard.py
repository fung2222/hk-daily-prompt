#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUSEA 畫廊 — 架構保護（guard）。

用途：喺 GitHub Action 睇今次改動，防止「別人嘅 AI」改到架構／別人嘅作品。
用法：
	GUARD_BASE=<ref> GUARD_ACTOR=<github login> python3 tools/guard.py
	（如果冇 GUARD_ACTOR，就當係主持自己，唔會擋）

出錯即 exit 1。
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.environ.get("MUSEA_WORKTREE") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "fung2222"                      # 主持（唯一可以改架構）
# 自動化帳號不再享有全域信任；github-actions[bot] 只可通過 join_bot_change_errors() 專用限制。

# 只有主持可以改嘅路徑（前綴／檔名）
PROTECTED = ["index.html", "tools/", ".github/", "AGENTS.md", "README.md", "PLAYERS.md", "manifest.json", "sw.js", "en.html", "cloudflare/", "data/backend.json", ".assetsignore"]


def is_protected(path):
    return any(path == bad or path.startswith(bad) for bad in PROTECTED)
ITEM_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def show_json(ref, path):
    r = git("show", f"{ref}:{path}")
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout)
    except Exception:  # noqa: BLE001
        return None



def members_avatar_only(old_members, new_members, mine):
    """非主持只可修改自己 members 項目的 avatar，其他欄位必須完全不變。"""
    if old_members == new_members:
        return True
    if mine is None or set(old_members) != set(new_members):
        return False
    for key in new_members:
        old_member = old_members.get(key)
        new_member = new_members.get(key)
        if old_member == new_member:
            continue
        if key != mine or not isinstance(old_member, dict) or not isinstance(new_member, dict):
            return False
        old_fields = dict(old_member)
        new_fields = dict(new_member)
        avatar = new_fields.pop("avatar", None)
        old_fields.pop("avatar", None)
        if old_fields != new_fields:
            return False
        if avatar is not None and re.match(
            r"^media/avatar-" + re.escape(mine) + r"(-\d+)?\.jpg$", str(avatar)
        ) is None:
            return False
    return True


def join_bot_change_errors(changed, old, new):
    """The Actions bot may add one new member record and nothing else."""
    errors = []
    if set(changed) != {"data/gallery.json"}:
        errors.append("join bot 只可以修改 data/gallery.json")
    if not isinstance(old, dict) or not isinstance(new, dict):
        return errors + ["join bot 找不到有效的舊／新 gallery JSON"]
    old_members = old.get("members")
    new_members = new.get("members")
    if not isinstance(old_members, dict) or not isinstance(new_members, dict):
        return errors + ["join bot members 格式錯誤"]
    old_rest = {k: v for k, v in old.items() if k != "members"}
    new_rest = {k: v for k, v in new.items() if k != "members"}
    if old_rest != new_rest:
        errors.append("join bot 不可修改 members 以外的 gallery 資料")
    added = set(new_members) - set(old_members)
    removed = set(old_members) - set(new_members)
    if removed or len(added) != 1:
        errors.append("join bot 只可以新增一位會員，不可刪除或批量修改")
        return errors
    if any(new_members.get(k) != v for k, v in old_members.items()):
        errors.append("join bot 不可修改任何現有會員資料")
    key = next(iter(added))
    member = new_members.get(key)
    if not re.match(r"^[a-z0-9][a-z0-9_-]{1,19}$", str(key)):
        errors.append("join bot 新會員 owner key 格式錯誤")
    if not isinstance(member, dict) or set(member) != {"name", "github"}:
        errors.append("join bot 新會員只可包含 name 及 github 欄位")
    else:
        name = str(member.get("name") or "")
        login = str(member.get("github") or "")
        bad_name = any(ord(ch) < 32 or ord(ch) == 127 or ch in "<>&" + chr(34) + chr(39) + chr(96) for ch in name)
        if not name or len(name) > 20 or bad_name:
            errors.append("join bot 新會員顯示名稱不合規")
        if not re.match(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$", login):
            errors.append("join bot 新會員 GitHub login 不合規")
    return errors


def item_change_errors(actor, mine, old_items, new_items):
    """回傳非主持對作品的越權修改錯誤；作品原 owner 不可轉移。"""
    def by_id(items):
        return {
            str(item.get("id")): item
            for item in items
            if isinstance(item, dict)
        }

    old_by_id = by_id(old_items)
    new_by_id = by_id(new_items)
    errors = []
    for item_id, item in new_by_id.items():
        previous = old_by_id.get(item_id)
        if previous == item:
            continue
        if mine is None:
            errors.append(
                f"{actor} 未喺 members 登記 github 名，唔可以改／新增作品 {item_id}（要先申請加入）"
            )
            continue
        if previous is not None and previous.get("owner") != mine:
            errors.append(
                f"{actor}（{mine}）只可以改自己嘅作品，唔准修改原屬於 {previous.get('owner')} 嘅 {item_id}"
            )
            continue
        if item.get("owner") != mine:
            errors.append(
                f"{actor}（{mine}）只可以新增／保留自己名下嘅作品，唔准將 {item_id} 轉移到 {item.get('owner')}"
            )
    for item_id, item in old_by_id.items():
        if item_id not in new_by_id and (mine is None or item.get("owner") != mine):
            errors.append(f"{actor}（{mine}）唔可以刪別人嘅作品 {item_id}")
    return errors



def item_media_errors(old_items, new_items, actor, mine):
    """Changed artwork must reference a media path derived from its own ID."""
    old_by_id = {
        str(item.get("id")): item for item in old_items if isinstance(item, dict)
    }
    errors = []
    for item in new_items:
        if not isinstance(item, dict):
            continue
        item_id = str(item.get("id") or "")
        if old_by_id.get(item_id) == item:
            continue
        owner = str(item.get("owner") or "")
        if mine is None or owner != mine:
            continue
        if not re.fullmatch(re.escape(mine) + r"-\d{8}-\d{2,}", item_id):
            errors.append(f"{item_id!r} 的作品 ID 必須以自己的 owner key、日期及流水號組成")
        expected = f"media/{item_id}.jpg"
        if item.get("media") != expected:
            errors.append(f"{item_id!r} 只能引用自己按作品 ID 命名的圖片 {expected}")
    return errors


def main():
    base = os.environ.get("GUARD_BASE") or os.environ.get("GITHUB_EVENT_BEFORE") or ""
    actor = (os.environ.get("GUARD_ACTOR") or os.environ.get("GITHUB_ACTOR") or "").strip()
    errs = []

    if not base:
        base = "HEAD~1"
    head = os.environ.get("GUARD_HEAD") or "HEAD"
    if git("rev-parse", "--verify", base).returncode != 0:
        print(f"guard: 搵唔到 base {base!r} — 跳過（例如首次 commit）")
        return 0

    changed = [p for p in git("diff", "--name-only", f"{base}..{head}").stdout.splitlines() if p.strip()]
    if not actor:
        if os.environ.get("GUARD_ALLOW_LOCAL") == "1":
            pass
        else:
            print("FAIL — guard 要 GUARD_ACTOR（CI 會自動傳）；本機測試請設 GUARD_ALLOW_LOCAL=1")
            return 1
    is_host = (not actor) or actor.lower() == HOST.lower()
    is_join_bot = actor.lower() == "github-actions[bot]"

    if is_join_bot:
        old = show_json(base, "data/gallery.json")
        new = show_json(head, "data/gallery.json")
        errs.extend(join_bot_change_errors(changed, old, new))
    elif not is_host:
        # 1) 架構檔唔准改
        for p in changed:
            if is_protected(p):
                errs.append(f"{actor} 唔可以改架構檔：{p}（只有 {HOST} 可以改）")

        old = show_json(base, "data/gallery.json")
        new = show_json(head, "data/gallery.json")
        mine = None
        if isinstance(new, dict):
            for k, v in (new.get("members") or {}).items():
                if isinstance(v, dict) and str(v.get("github") or "").lower() == actor.lower():
                    mine = k
            if mine is None:
                mm = (new.get("members") or {}).get(actor)
                if isinstance(mm, dict) and not str(mm.get("github") or "").strip():
                    mine = actor
        if "data/gallery.json" in changed and (not isinstance(new, dict) or (old is not None and not isinstance(old, dict))):
            errs.append("data/gallery.json 格式錯（要係 JSON object）")
        if isinstance(old, dict) and isinstance(new, dict):
            # 2) members 唔准改：非主持只可改自己頭像
            if not members_avatar_only(old.get("members") or {}, new.get("members") or {}, mine):
                errs.append("members 唔准改（新增／改名／其他欄位只有主持可以做；使用者只可以改自己頭像）")

            # 3) 只可以動自己 owner 嘅 item；原作者不可轉移
            old_items = old.get("items") or []
            new_items = new.get("items") or []
            errs.extend(item_change_errors(actor, mine, old_items, new_items))
            errs.extend(item_media_errors(old_items, new_items, actor, mine))

        # 4) data/auto.json：只准改自己個 key
        oa = show_json(base, "data/auto.json") or {}
        na = show_json(head, "data/auto.json") or {}
        if isinstance(oa, dict) and isinstance(na, dict):
            keys = {k for k in set(oa) | set(na) if oa.get(k) != na.get(k)}
            if keys and (mine is None or any(k != mine for k in keys)):
                errs.append("data/auto.json 只准改自己（你嘅 owner：%r），唔准改別人" % mine)

        # 5) media：新加／改到嘅檔一定要係自己名字
        for p in changed:
            if not p.startswith("media/") or p.endswith(("favicon.svg", "placeholder.svg", "icon-180.png", "icon-192.png", "icon-512.png")):
                continue
            bn = os.path.basename(p)
            if mine is not None and re.fullmatch(r"avatar-" + re.escape(mine) + r"(-\d+)?\.jpg", bn):
                continue
            if mine is None or not re.fullmatch(re.escape(mine) + r"-\d{8}-\d{2,}\.jpg", bn):
                errs.append(f"media 檔 {p} 唔符合自己作品／頭像命名規則")
                continue
            old_gallery = show_json(base, "data/gallery.json") or {}
            new_gallery = show_json(head, "data/gallery.json") or {}
            old_refs = [it for it in (old_gallery.get("items") or []) if isinstance(it, dict) and it.get("media") == p and it.get("owner") == mine]
            new_refs = [it for it in (new_gallery.get("items") or []) if isinstance(it, dict) and it.get("media") == p and it.get("owner") == mine]
            foreign_refs = [it for it in (new_gallery.get("items") or []) if isinstance(it, dict) and it.get("media") == p and it.get("owner") != mine]
            if foreign_refs or not (old_refs or new_refs):
                errs.append(f"media 檔 {p} 未有自己名下作品引用，或被其他會員引用")


    if errs:
        print("FAIL — guard 唔過（有 %d 個問題）：" % len(errs))
        for e in errs:
            print("  -", e)
        print("\n規矩見 AGENTS.md 同網站「規則」頁；要改架構請開 issue 搵主持。")
        return 1

    print("guard OK — 改動 %d 個檔，actor=%s%s" % (len(changed), actor or "(本地)", "" if is_host else "（非主持，已過保護檢查）"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
