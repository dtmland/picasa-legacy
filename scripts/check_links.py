#!/usr/bin/env python3
"""Check relative links and heading anchors in the repository's Markdown files.

Usage: python scripts/check_links.py [paths...]
Default paths: README.md, overview.md, docs/, ini/, spec/, implementations/

Exit status 1 if any link is broken. External links (http, https, mailto, ...)
are not fetched.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = ["README.md", "overview.md", "docs", "ini", "spec", "implementations"]
LINK = re.compile(r"!?\[(?:[^\]\n]|\[[^\]\n]*\])*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")
SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:", re.I)


def slug(text: str) -> str:
    """GitHub-style heading anchor."""
    text = text.replace("`", "")
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = unicodedata.normalize("NFKC", text).lower()
    out = []
    for ch in text:
        if ch.isalnum() or ch in "-_":
            out.append(ch)
        elif ch.isspace():
            out.append("-")
    return "".join(out)


def anchors_of(path: Path, cache: dict) -> set:
    if path in cache:
        return cache[path]
    seen: dict = {}
    result = set()
    in_fence = False
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if m:
            s = slug(m.group(2))
            n = seen.get(s, 0)
            seen[s] = n + 1
            result.add(s if n == 0 else f"{s}-{n}")
    cache[path] = result
    return result


def iter_markdown(paths):
    for p in paths:
        p = ROOT / p
        if p.is_file() and p.suffix == ".md":
            yield p
        elif p.is_dir():
            yield from sorted(p.rglob("*.md"))


def main(argv) -> int:
    paths = argv or DEFAULT
    cache: dict = {}
    bad = 0
    checked = 0
    for md in iter_markdown(paths):
        in_fence = False
        rel = md.relative_to(ROOT)
        for lineno, line in enumerate(md.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if FENCE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for m in LINK.finditer(re.sub(r"`[^`]*`", "", line)):
                target = m.group(1)
                if SCHEME.match(target):
                    continue
                checked += 1
                path_part, _, frag = target.partition("#")
                dest = md if not path_part else (md.parent / unquote(path_part)).resolve()
                if not dest.exists():
                    print(f"{rel}:{lineno}: missing file: {target}")
                    bad += 1
                elif frag and dest.is_file() and dest.suffix == ".md":
                    if unquote(frag).lower() not in anchors_of(dest, cache):
                        print(f"{rel}:{lineno}: missing anchor: {target}")
                        bad += 1
    print(f"{checked} relative links checked, {bad} broken")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
