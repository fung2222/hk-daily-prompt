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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "fung2222"                      # 主持（唯一可以改架構）
# 受信任嘅自動化（join workflow 用 GITHUB_TOKEN 推；workflow 本身受 CODEOWNERS 保護）
TRUSTED = {HOST.lower(), "github-actions[bot]"}

# 只有主持可以改嘅路徑（前綴／檔名）
PROTECTED = ["index.html", "tools/", ".github/", "AGENTS.md", "README.md", "PLAYERS.md", "manifest.json", "sw.js", "en.html"]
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


def main():
    base = os.environ.get("GUARD_BASE") or os.environ.get("GITHUB_EVENT_BEFORE") or ""
    actor = (os.environ.get("GUARD_ACTOR") or os.environ.get("GITHUB_ACTOR") or "").strip()
    errs = []

    if not base:
        base = "HEAD~1"
    if git("rev-parse", "--verify", base).returncode != 0:
        print(f"guard: 搵唔到 base {base!r} — 跳過（例如首次 commit）")
        return 0

    changed = [p for p in git("diff", "--name-only", f"{base}..HEAD").stdout.splitlines() if p.strip()]
    if not actor:
        if os.environ.get("GUARD_ALLOW_LOCAL") == "1":
            pass
        else:
            print("FAIL — guard 要 GUARD_ACTOR（CI 會自動傳）；本機測試請設 GUARD_ALLOW_LOCAL=1")
            return 1
    is_host = (not actor) or actor.lower() in TRUSTED

    if not is_host:
        # 1) 架構檔唔准改
        for p in changed:
            for bad in PROTECTED:
                if p == bad or p.startswith(bad):
                    errs.append(f"{actor} 唔可以改架構檔：{p}（只有 {HOST} 可以改）")

        old = show_json(base, "data/gallery.json")
        new = show_json("HEAD", "data/gallery.json")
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
            # 2) members 唔准改
            if (old.get("members") or {}) != (new.get("members") or {}):
                o_m = old.get("members") or {}
                n_m = new.get("members") or {}
                ok_avatar = (mine is not None and set(o_m) == set(n_m))
                if ok_avatar:
                    for k in n_m:
                        if o_m.get(k) == n_m.get(k):
                            continue
                        if k != mine:
                            ok_avatar = False; break
                        a1 = dict(o_m.get(k) or {}); a2 = dict(n_m.get(k) or {})
                        av = a2.pop("avatar", None); a1.pop("avatar", None)
                        ok_av = av is None or re.match(r"^media/avatar-" + re.escape(mine) + r"(-\d+)?\.jpg$", str(av)) is not None
                        if a1 != a2 or not ok_av:
                            ok_avatar = False; break
                if not ok_avatar:
                    errs.append("members 唔准改（加人／改名只有主持可以做；玩家只可以改自己頭像）")

            # 3) 只可以動自己 owner 嘅 item
            def by_id(g):
                return {str(x.get("id")): x for x in (g.get("items") or []) if isinstance(x, dict)}

            o, n = by_id(old), by_id(new)
            for iid, item in n.items():
                previous = o.get(iid)
                if previous == item:
                    continue
                if mine is None:
                    errs.append(f"{actor} 未喺 members 登記 github 名，唔可以改／新增作品 {iid}（要先申請加入）")
                    continue
                # Existing item ownership is immutable for non-host actors.
                # Checking only the new owner would let a user claim another
                # member's item by changing its owner field to themselves.
                if previous is not None and previous.get("owner") != mine:
                    errs.append(f"{actor}（{mine}）只可以改自己嘅作品，唔准修改原屬於 {previous.get('owner')} 嘅 {iid}")
                    continue
                if item.get("owner") != mine:
                    errs.append(f"{actor}（{mine}）只可以新增／保留自己名下嘅作品，唔准將 {iid} 轉移到 {item.get('owner')}")
            for iid in o:
                if iid not in n and (mine is None or o[iid].get("owner") != mine):
                    errs.append(f"{actor}（{mine}）唔可以刪別人嘅作品 {iid}")

        # 4) data/auto.json：只准改自己個 key
        oa = show_json(base, "data/auto.json") or {}
        na = show_json("HEAD", "data/auto.json") or {}
        if isinstance(oa, dict) and isinstance(na, dict):
            keys = {k for k in set(oa) | set(na) if oa.get(k) != na.get(k)}
            if keys and (mine is None or any(k != mine for k in keys)):
                errs.append("data/auto.json 只准改自己（你嘅 owner：%r），唔准改別人" % mine)

        # 5) media：新加／改到嘅檔一定要係自己名字
        for p in changed:
            if not p.startswith("media/") or p.endswith(("favicon.svg", "placeholder.svg", "icon-180.png", "icon-192.png", "icon-512.png")):
                continue
            bn = os.path.basename(p)
            if mine is not None and re.match(r"^avatar-" + re.escape(mine) + r"(-\d+)?\.jpg$", bn):
                continue
            if mine is None or not bn.startswith(mine + "-"):
                errs.append(f"media 檔 {p} 唔係你自己名字開頭（要 media/<owner>-YYYYMMDD-NN.ext）")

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
