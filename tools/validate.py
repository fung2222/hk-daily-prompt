#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""香港每日題目 — data/*.json 驗證器。

用法：python3 tools/validate.py
	exit 0 = 全部通過；exit 1 = 有錯（會列印原因）。

規則：
	- data/game.json: title、start（YYYY-MM-DD）、owners（至少 1 個）
	- data/prompts.json: prompts 係非空字串陣列（題庫，建議 100 個）
	- data/entries.json: entries —
		* day 整數 ≥ 1
		* owner 要喺 owners 裡面
		* title 必填（≤ 40 字）、story 必填（≤ 1000 字）
		* media 要喺 media/ 之下、個檔存在、ext 係圖或片
		* 同一 day 同一個 owner 只可以有一件作品
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".mp4", ".webm", ".mov"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


def main():
    errs = []
    try:
        game = load("game.json")
        prompts = load("prompts.json")
        entries = load("entries.json")
    except Exception as e:  # noqa: BLE001
        print(f"FAIL 讀唔到 data/*.json: {e}")
        return 1

    owners = game.get("owners") or {}
    if not owners:
        errs.append("game.json: owners 係空")
    if not DATE_RE.match(str(game.get("start") or "")):
        errs.append("game.json: start 要係 YYYY-MM-DD")
    if not str(game.get("title") or "").strip():
        errs.append("game.json: 冇 title")

    ps = prompts.get("prompts")
    if not isinstance(ps, list) or not ps:
        errs.append("prompts.json: prompts 要係非空陣列")
        ps = []
    if len(ps) != len(set(ps)):
        errs.append("prompts.json: 有重複題目")
    for i, p in enumerate(ps):
        if not isinstance(p, str) or not p.strip():
            errs.append(f"prompts.json: 第 {i+1} 個唔係非空字串")

    es = entries.get("entries")
    if not isinstance(es, list):
        errs.append("entries.json: entries 要係陣列")
        es = []

    seen = set()
    for i, e in enumerate(es):
        tag = f"entry#{i+1}"
        day = e.get("day")
        if isinstance(day, bool) or not isinstance(day, int) or day < 1:
            errs.append(f"{tag}: day={day!r} 要係整數 ≥ 1")
        if e.get("owner") not in owners:
            errs.append(f"{tag}: owner {e.get('owner')!r} 不在 owners")
        key = (day, e.get("owner"))
        if key in seen:
            errs.append(f"{tag}: 第 {day} 日 {e.get('owner')} 已有作品（每日每人只可以一件）")
        seen.add(key)
        t = str(e.get("title") or "")
        s = str(e.get("story") or "")
        if not t.strip():
            errs.append(f"{tag}: 冇 title")
        elif len(t) > 40:
            errs.append(f"{tag}: title 太長（{len(t)} > 40）")
        if not s.strip():
            errs.append(f"{tag}: 冇 story（作品一定要有故事文字）")
        elif len(s) > 1000:
            errs.append(f"{tag}: story 太長（{len(s)} > 1000）")
        m = str(e.get("media") or "")
        if not m.startswith("media/"):
            errs.append(f"{tag}: media 要喺 media/ 之下")
        elif not os.path.isfile(os.path.join(ROOT, m)):
            errs.append(f"{tag}: 搵唔到檔案 {m}")
        elif os.path.splitext(m)[1].lower() not in MEDIA_EXT:
            errs.append(f"{tag}: 檔案類型唔支援 {m}")

    if errs:
        print("FAIL — 有 %d 個問題：" % len(errs))
        for e in errs:
            print("  -", e)
        return 1

    print("OK — 題庫 %d 條；作品 %d 件；owners=%s" % (len(ps), len(es), list(owners)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
