#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 GitHub issue 表單（上載作品）轉成 data/entries.json 一件作品。

環境變數：
	ISSUE_BODY   issue 內容
	ISSUE_NUMBER（只用嚟 print）
	GH_TOKEN     optional（下載私有用戶附件時用）
"""
import json
import mimetypes
import os
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT_BY_TYPE = {
    "image/png": ".png", "image/jpeg": ".jpg", "image/jpg": ".jpg",
    "image/webp": ".webp", "image/gif": ".gif", "image/svg+xml": ".svg",
    "video/mp4": ".mp4", "video/webm": ".webm", "video/quicktime": ".mov",
}
MAX_BYTES = 15 * 1024 * 1024


def field(body, name):
    pat = re.compile(r"###\s*" + re.escape(name) + r"[^\n]*\n+(.*?)(?=\n###\s|\Z)", re.S)
    m = pat.search(body)
    return m.group(1).strip() if m else ""


def fetch(url, token):
    def once(auth):
        req = urllib.request.Request(url, headers={"User-Agent": "hk-daily-prompt-bot"})
        if auth:
            req.add_header("Authorization", "Bearer " + token)
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.read(), r.headers.get("Content-Type", "")
    try:
        return once(False)
    except Exception:
        if token:
            return once(True)
        raise


def main():
    body = os.environ.get("ISSUE_BODY", "")
    num = os.environ.get("ISSUE_NUMBER", "?")
    token = os.environ.get("GH_TOKEN", "")

    game = json.loads((ROOT / "data" / "game.json").read_text(encoding="utf-8"))
    entries_path = ROOT / "data" / "entries.json"
    data = json.loads(entries_path.read_text(encoding="utf-8"))

    day_raw = field(body, "第幾日")
    m = re.search(r"\d+", day_raw)
    if not m:
        print("FAIL 第幾日 讀唔到數字: %r" % day_raw)
        return 1
    day = int(m.group())
    if day < 1:
        print("FAIL 第幾日 要 ≥ 1")
        return 1

    owner = field(body, "邊個").strip().lower()
    if owner not in game.get("owners", {}):
        print("FAIL 邊個 %r 唔喺 owners (%s)" % (owner, list(game.get("owners", {}))))
        return 1

    title = field(body, "標題").strip()
    story = field(body, "故事").strip()
    media_block = field(body, "圖或片")
    if not title or not story:
        print("FAIL 冇標題或故事")
        return 1

    if any(e.get("day") == day and e.get("owner") == owner for e in data.get("entries", [])):
        print("FAIL 第 %d 日 %s 已經有作品" % (day, owner))
        return 1

    urls = re.findall(r"https?://[^\s\)\"<>]+", media_block)
    if not urls:
        print("FAIL 搵唔到圖或片 URL")
        return 1
    url = urls[0].rstrip(".,)")

    blob, ctype = fetch(url, token)
    if len(blob) > MAX_BYTES:
        print("FAIL 檔案太大 (%d bytes)" % len(blob))
        return 1
    ctype = (ctype or "").split(";")[0].strip().lower()
    ext = EXT_BY_TYPE.get(ctype)
    if not ext:
        ext = pathlib.Path(url.split("?")[0]).suffix.lower()
        if ext not in EXT_BY_TYPE.values():
            ext = mimetypes.guess_extension(ctype) or ".png"
    out_rel = "media/day%02d-%s%s" % (day, owner, ext)
    (ROOT / out_rel).write_bytes(blob)

    data.setdefault("entries", []).append({
        "day": day, "owner": owner, "title": title, "story": story, "media": out_rel,
    })
    entries_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # validate
    import subprocess
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "validate.py")], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode != 0:
        print("FAIL validate 唔過 — 還原")
        return 1
    print("OK issue #%s -> day %d %s %s (%s, %d bytes)" % (num, day, owner, title, out_rel, len(blob)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
