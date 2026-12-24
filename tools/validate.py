#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""香港怪獸卡 — data/cards.json 驗證器。

用法：python3 tools/validate.py
	exit 0 = 全部通過；exit 1 = 有錯（會列印原因）。
規則（同 README 一致）：
	- 每張卡：atk 10–50、def 0–40、hp 20–60；atk+def+hp ≤ 120
	- id：細寫英數（可以有 '-'），不可重複
	- owner：要在 data/cards.json 嘅 "owners" 裡面
	- image：要喺 media/ 之下而且個檔存在
	- skill：≤ 30 字（風味字，唔影響對戰）
	- name、prompt 必填，prompt ≤ 300 字
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUDGET = 120
RANGES = {"atk": (10, 50), "def": (0, 40), "hp": (20, 60)}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,30}$")


def main():
    path = os.path.join(ROOT, "data", "cards.json")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:  # noqa: BLE001
        print(f"FAIL 讀唔到 {path}: {e}")
        return 1

    errs = []
    owners = data.get("owners") or {}
    cards = data.get("cards") or []
    if not owners:
        errs.append("owners 係空")
    if not cards:
        errs.append("cards 係空（至少要有一張卡）")

    seen = set()
    for i, c in enumerate(cards):
        tag = c.get("id") or f"#{i}"
        cid = str(c.get("id") or "")
        if not ID_RE.match(cid):
            errs.append(f"{tag}: id 唔合法（只可以 a-z 0-9 -）")
        if cid in seen:
            errs.append(f"{tag}: id 重複")
        seen.add(cid)

        if c.get("owner") not in owners:
            errs.append(f"{tag}: owner {c.get('owner')!r} 不在 owners 裡面")
        if not str(c.get("name") or "").strip():
            errs.append(f"{tag}: 冇 name")

        total = 0
        for k, (lo, hi) in RANGES.items():
            v = c.get(k)
            if isinstance(v, bool) or not isinstance(v, int):
                errs.append(f"{tag}: {k}={v!r} 要係整數")
            elif not (lo <= v <= hi):
                errs.append(f"{tag}: {k}={v} 要在 {lo}–{hi}")
            else:
                total += v
        if total > BUDGET:
            errs.append(f"{tag}: atk+def+hp={total} 超過上限 {BUDGET}")

        img = str(c.get("image") or "")
        if not img.startswith("media/"):
            errs.append(f"{tag}: image 要喺 media/ 之下")
        elif not os.path.isfile(os.path.join(ROOT, img)):
            errs.append(f"{tag}: 搵唔到圖 {img}")

        if len(str(c.get("skill") or "")) > 30:
            errs.append(f"{tag}: skill 超過 30 字")
        if len(str(c.get("prompt") or "")) > 300:
            errs.append(f"{tag}: prompt 超過 300 字")

    if errs:
        print("FAIL — 有 %d 個問題：" % len(errs))
        for e in errs:
            print("  -", e)
        return 1

    by_owner = {}
    for c in cards:
        by_owner.setdefault(c["owner"], []).append(c["id"])
    print("OK — %d 張卡：%s" % (len(cards), ", ".join(f"{k}={len(v)}" for k, v in by_owner.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
