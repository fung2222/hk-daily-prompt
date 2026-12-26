#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUSEA 畫廊 — data/gallery.json 驗證器。

用法：python3 tools/validate.py
	exit 0 = 通過；exit 1 = 有錯（會列印原因）。

規則：
	- data/gallery.json: members（非空）、items（陣列）
	- 每個 member 要有 name
	- 每個 item：
		* id：非空、唯一、[a-z0-9-_.]
		* owner：一定要喺 members 裡面
		* media：喺 media/ 之下、個檔存在、係圖、≤ 2MB
		* prompt：必填、非空（≤ 2000 字）——朋友靠佢抄風格
		* at：ISO 時間（例 2026-12-25T09:30:00+08:00）
		* 建議 9:16 直幅（唔係 9:16 只會 WARN，唔算錯）
"""
import json
import os
import re
import struct
import sys

ROOT = os.environ.get("MUSEA_WORKTREE") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
MAX_BYTES = 2 * 1024 * 1024
ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")
TARGET = 9 / 16


def dims_of(path):
    """讀 PNG / JPEG / WebP / SVG 邊長（讀唔到就 return None）。"""
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".svg":
            head = open(path, encoding="utf-8", errors="ignore").read(2000)
            m = re.search(r'viewBox="\s*[\d.\-]+\s+[\d.\-]+\s+([\d.]+)\s+([\d.]+)', head)
            if m:
                return float(m.group(1)), float(m.group(2))
            w = re.search(r'width="([\d.]+)', head)
            h = re.search(r'height="([\d.]+)', head)
            if w and h:
                return float(w.group(1)), float(h.group(1))
            return None
        with open(path, "rb") as f:
            head = f.read(4096)
        if ext == ".png" and head[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", head[16:24])
            return w, h
        if ext in (".jpg", ".jpeg"):
            f = open(path, "rb")
            f.seek(2)
            while True:
                b = f.read(1)
                if not b:
                    return None
                if b != b"\xff":
                    continue
                marker = f.read(1)
                if marker in (b"\xc0", b"\xc1", b"\xc2", b"\xc3", b"\xc5", b"\xc6", b"\xc7",
                              b"\xc9", b"\xca", b"\xcb", b"\xcd", b"\xce", b"\xcf"):
                    f.read(3)
                    h, w = struct.unpack(">HH", f.read(4))
                    f.close()
                    return w, h
                if marker in (b"\xd8", b"\xd9"):
                    continue
                seg = f.read(2)
                if len(seg) < 2:
                    return None
                f.seek(struct.unpack(">H", seg)[0] - 2, 1)
        if ext == ".webp" and head[:4] == b"RIFF":
            if head[12:16] == b"VP8X":
                w = 1 + int.from_bytes(head[24:27], "little")
                h = 1 + int.from_bytes(head[27:30], "little")
                return w, h
            return None
    except Exception:  # noqa: BLE001
        return None
    return None


def main():
    errs, warns = [], []
    path = os.path.join(ROOT, "data", "gallery.json")
    try:
        with open(path, encoding="utf-8") as f:
            gal = json.load(f)
    except Exception as e:  # noqa: BLE001
        print(f"FAIL 讀唔到 data/gallery.json: {e}")
        return 1

    members = gal.get("members")
    if not isinstance(members, dict) or not members:
        errs.append("gallery.json: members 係空或唔係物件")
        members = {}
    for k, v in members.items():
        if not isinstance(v, dict) or not str(v.get("name") or "").strip():
            errs.append(f"gallery.json: member {k!r} 要有 name")
            continue
        if any(ch in str(v.get("name")) for ch in "<>&\"'"):
            errs.append(f"gallery.json: member {k!r} 嘅 name 唔可以含 < > & 引號")
        md = v.get("model")
        if md is not None and (not isinstance(md, str) or len(md) > 40):
            errs.append(f"gallery.json: member {k!r} 嘅 model 要係 ≤40 字字串")
        av = v.get("avatar")
        if av is not None:
            if not isinstance(av, str) or not re.match(r"^media/avatar-" + re.escape(k) + r"(-\d+)?\.jpg$", av) or not os.path.isfile(os.path.join(ROOT, av)):
                errs.append(f"gallery.json: member {k!r} 嘅 avatar 要係 media/ 之下存在嘅圖")
            elif os.path.getsize(os.path.join(ROOT, av)) > MAX_BYTES:
                errs.append(f"gallery.json: member {k!r} 嘅 avatar 太大（>2MB）")

    items = gal.get("items")
    if not isinstance(items, list):
        errs.append("gallery.json: items 要係陣列")
        items = []

    seen_ids = set()
    for i, it in enumerate(items):
        tag = f"item#{i+1}"
        if not isinstance(it, dict):
            errs.append(f"{tag}: 唔係物件")
            continue
        iid = str(it.get("id") or "")
        if not iid.strip():
            errs.append(f"{tag}: 冇 id")
        elif not ID_RE.match(iid):
            errs.append(f"{tag}: id {iid!r} 只可以用英文字母／數字／- _ .")
        elif iid in seen_ids:
            errs.append(f"{tag}: id {iid!r} 重複")
        seen_ids.add(iid)

        owner = str(it.get("owner") or "")
        if owner not in members:
            errs.append(f"{tag}: owner {owner!r} 唔喺 members")
        elif not re.fullmatch(r"[a-z0-9][a-z0-9_-]{1,19}", owner):
            errs.append(f"{tag}: owner key 格式不正確")
        if owner and not iid.startswith(owner + "-"):
            errs.append(f"{tag}: id 必須以 owner key {owner!r} 開頭")

        media = str(it.get("media") or "")
        expected_media = f"media/{iid}.jpg"
        full = os.path.join(ROOT, media)
        if media != expected_media:
            errs.append(f"{tag}: media 必須係 {expected_media!r}，不可引用其他會員或任意路徑")
        if not re.fullmatch(r"media/[a-z0-9][a-z0-9_-]{1,19}-\d{8}-\d{2,}\.jpg", media):
            errs.append(f"{tag}: media 路徑格式不正確")
        if not media.startswith("media/") or ".." in media.split("/"):
            errs.append(f"{tag}: media 要係 media/ 之下的安全相對路徑")
        elif not os.path.isfile(full):
            errs.append(f"{tag}: 搵唔到檔案 {media}")
        else:
            ext = os.path.splitext(media)[1].lower()
            if ext not in IMG_EXT:
                errs.append(f"{tag}: {media} 唔係圖（要用 png/jpg/webp/svg）")
            size = os.path.getsize(full)
            if size > MAX_BYTES:
                errs.append(f"{tag}: {media} 太大（{size/1048576:.2f}MB > 2MB）")
            d = dims_of(full)
            if d and d[0] and d[1]:
                ratio = d[0] / d[1]
                if abs(ratio - TARGET) > 0.02:
                    warns.append(f"{tag}: {media} 係 {int(d[0])}×{int(d[1])}（比例 {ratio:.3f}），唔係 9:16")

        prompt = str(it.get("prompt") or "")
        if not prompt.strip():
            errs.append(f"{tag}: 冇 prompt（每張相一定要有提示詞）")
        elif len(prompt) > 2000:
            errs.append(f"{tag}: prompt 太長（{len(prompt)} > 2000）")

        at = str(it.get("at") or "")
        if not at.strip():
            errs.append(f"{tag}: 冇 at（ISO 時間，例 2026-12-25T09:30:00+08:00）")
        elif "T" not in at:
            errs.append(f"{tag}: at {at!r} 唔似 ISO 時間")

        md = it.get("model")
        if md is not None and (not isinstance(md, str) or len(md) > 40):
            errs.append(f"{tag}: model 要係 ≤40 字字串（用邊個大模型）")

        # ord：手動排位（可唔寫；有就一定要係整數，數字細排前）
        if "ord" in it and (isinstance(it["ord"], bool) or not isinstance(it["ord"], int)):
            errs.append(f"{tag}: ord 要係整數（手動排位用，可以唔寫）")



    # data/auto.json（每日自動開關；冇呢個檔都得）
    auto_path = os.path.join(ROOT, "data", "auto.json")
    auto_n = 0
    if os.path.isfile(auto_path):
        try:
            with open(auto_path, encoding="utf-8") as f:
                auto = json.load(f)
        except Exception as e:  # noqa: BLE001
            errs.append(f"auto.json: 唔係有效 JSON（{e}）")
            auto = {}
        if not isinstance(auto, dict):
            errs.append("auto.json: 要係物件，例如 {\"roy\": {\"enabled\": true}}")
        else:
            auto_n = len(auto)
            for k, v in auto.items():
                if k not in members:
                    errs.append(f"auto.json: {k!r} 唔喺 members")
                if not isinstance(v, dict):
                    errs.append(f"auto.json: {k!r} 要係物件")
                    continue
                if "last" in v and not (isinstance(v["last"], str) and len(v["last"]) <= 40):
                    errs.append(f"auto.json: {k!r} 嘅 last 要係字串（ISO 時間）")
                if not isinstance(v.get("enabled"), bool):
                    errs.append(f"auto.json: {k!r} 嘅 enabled 要 true／false")
                pr = v.get("prompt")
                if pr is not None and (not isinstance(pr, str) or len(pr) > 500):
                    errs.append(f"auto.json: {k!r} 嘅 prompt 要係字串（≤500 字）")

    for hf in ("index.html", "en.html"):
        hp = os.path.join(ROOT, hf)
        if os.path.isfile(hp):
            with open(hp, encoding="utf-8") as fh:
                hs = fh.read()
            if ".rules details.sec" not in hs:
                errs.append(f"{hf}: 手冊 accordion CSS（.rules details.sec）唔見咗（手冊會變全白字）")

    for w in warns:
        print("WARN —", w)
    if errs:
        print("FAIL — 有 %d 個問題：" % len(errs))
        for e in errs:
            print("  -", e)
        return 1

    print("OK — 成員 %d 個（%s）；作品 %d 件；提示詞齊全；每日自動設定 %d 個"
          % (len(members), ", ".join(members), len(items), auto_n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
