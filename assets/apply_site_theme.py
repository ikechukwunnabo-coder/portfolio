#!/usr/bin/env python3
"""Add the shared portfolio theme assets to every HTML page in the site."""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_ROOT = HERE.parent

LINK_RE = re.compile(r"<link[^>]+href=[\"'][^\"']*theme\.css[\"'][^>]*>", re.I)
SCRIPT_RE = re.compile(
    r"<script[^>]+src=[\"'][^\"']*theme\.js[\"'][^>]*>\s*</script>", re.I
)
THEME_COLOR_RE = re.compile(
    r"<meta[^>]+name=[\"']theme-color[\"'][^>]*>", re.I
)
HEAD_RE = re.compile(r"</head>", re.I)


def relative_asset(page: Path, name: str) -> str:
    return Path(os.path.relpath(HERE / name, page.parent)).as_posix()


def theme_page(page: Path) -> tuple[bool, list[str]]:
    text = page.read_text(encoding="utf-8")
    original = text
    notes: list[str] = []

    if not HEAD_RE.search(text):
        return False, ["no </head> found"]

    if not THEME_COLOR_RE.search(text):
        text = re.sub(
            r"(<meta[^>]+name=[\"']viewport[\"'][^>]*>)",
            r'\1\n<meta name="theme-color" content="#f6f5f0">',
            text,
            count=1,
            flags=re.I,
        )
        notes.append("theme-color")

    tags: list[str] = []
    if not LINK_RE.search(text):
        tags.append(f'<link rel="stylesheet" href="{relative_asset(page, "theme.css")}">')
        notes.append("theme.css")
    if not SCRIPT_RE.search(text):
        tags.append(f'<script src="{relative_asset(page, "theme.js")}"></script>')
        notes.append("theme.js")

    if tags:
        text = HEAD_RE.sub("\n".join(tags) + "\n</head>", text, count=1)

    if text != original:
        page.write_text(text, encoding="utf-8")
        return True, notes
    return False, notes


def main() -> None:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_ROOT
    pages = sorted(
        page
        for page in root.rglob("*.html")
        if not any(part.startswith(".") for part in page.relative_to(root).parts)
    )

    changed = 0
    skipped = 0
    for page in pages:
        updated, notes = theme_page(page)
        label = page.relative_to(root).as_posix()
        if updated:
            changed += 1
            print(f"updated  {label}  ({', '.join(notes)})")
        else:
            skipped += 1
            print(f"themed   {label}")

    print(f"\n{changed} updated, {skipped} already complete, {len(pages)} HTML pages")


if __name__ == "__main__":
    main()
