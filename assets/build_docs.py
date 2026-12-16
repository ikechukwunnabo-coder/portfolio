#!/usr/bin/env python3
"""Render a Markdown document to a styled, self-contained HTML file.

Usage:
    python build_docs.py <input.md> <output.html> [title]

The HTML embeds the shared doc.css for a portable fallback, then links the
portfolio theme so the document picks up the site-wide navigation and palette.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
CSS_PATH = HERE / "doc.css"

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f6f5f0">
<title>{title}</title>
<style>
{css}
</style>
<link rel="stylesheet" href="{theme_css}">
<script src="{theme_js}"></script>
</head>
<body>
<main class="wrap">
{body}
</main>
</body>
</html>
"""


def asset_path(out_path: Path, name: str) -> str:
    relative = os.path.relpath(HERE / name, out_path.parent)
    return Path(relative).as_posix()


def render(md_path: Path, out_path: Path, title: str) -> None:
    text = md_path.read_text(encoding="utf-8")
    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "toc", "sane_lists", "attr_list"],
    )
    css = CSS_PATH.read_text(encoding="utf-8")
    html = TEMPLATE.format(
        title=title,
        css=css,
        body=body,
        theme_css=asset_path(out_path, "theme.css"),
        theme_js=asset_path(out_path, "theme.js"),
    )
    out_path.write_text(html, encoding="utf-8")
    print(f"wrote {out_path} ({len(html):,} bytes)")


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit("usage: build_docs.py <input.md> <output.html> [title]")
    md_path = Path(sys.argv[1]).resolve()
    out_path = Path(sys.argv[2]).resolve()
    title = sys.argv[3] if len(sys.argv) > 3 else md_path.stem.replace("-", " ").title()
    render(md_path, out_path, title)


if __name__ == "__main__":
    main()
