#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract each page's inline JavaScript and run Node's parser check."""
import os
import re
import subprocess
import tempfile

ROOT = os.environ.get("MUSEA_WORKTREE") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ("index.html", "en.html")


def main():
    for page in PAGES:
        path = os.path.join(ROOT, page)
        with open(path, encoding="utf-8") as handle:
            html = handle.read()
        scripts = []
        for match in re.finditer(r"<script\b([^>]*)>([\s\S]*?)</script>", html, re.IGNORECASE):
            attrs, body = match.group(1), match.group(2)
            if re.search(r"\bsrc\s*=", attrs, re.IGNORECASE):
                continue
            if body.strip():
                scripts.append(body)
        if len(scripts) != 1:
            raise SystemExit(f"FAIL — {page}: expected 1 inline script, found {len(scripts)}")
        fd, temp_path = tempfile.mkstemp(prefix="musea-", suffix=".js")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(scripts[0])
            result = subprocess.run(["node", "--check", temp_path], capture_output=True, text=True)
            if result.returncode:
                print(result.stdout, end="")
                print(result.stderr, end="")
                raise SystemExit(f"FAIL — node --check: {page}")
            print(f"OK — node --check {page}")
        finally:
            os.unlink(temp_path)


if __name__ == "__main__":
    main()
