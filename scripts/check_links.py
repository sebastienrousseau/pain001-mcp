#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Check local Markdown links and built HTML author footers.

Runs offline with the Python standard library:

* Validates relative Markdown links and ``#heading`` anchors across the
  repository's Markdown files.
* With ``--html-dir DIR``, verifies every built HTML page contains the
  canonical author link required by ``AGENTS.md`` section 7.1.2.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
AUTHOR_LINK = (
    '<a href="https://sebastienrousseau.com/" rel="author">'
    "Sebastien Rousseau</a>"
)
SKIP_DIRS = {
    ".git",
    ".venv",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "build",
    "dist",
    "htmlcov",
    "mutants",
    "node_modules",
    "_build",
}
FENCE_RE = re.compile(r"(?ms)^[ \t]*(```|~~~).*?^[ \t]*\1[ \t]*$")
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HEADING_RE = re.compile(r"(?m)^#{1,6}\s+(.+?)\s*$")
SCHEMES = ("http://", "https://", "mailto:", "pain001://")


def slugify(heading: str) -> str:
    """Convert a Markdown heading to its GitHub-style anchor slug."""
    cleaned = re.sub(r"`([^`]*)`", r"\1", heading)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    cleaned = cleaned.strip().lower()
    cleaned = re.sub(r"[^\w\s-]", "", cleaned)
    return re.sub(r"\s+", "-", cleaned)


def anchors_in(path: Path) -> set[str]:
    """Collect heading anchor slugs declared in a Markdown file."""
    text = FENCE_RE.sub("", path.read_text(encoding="utf-8"))
    found: set[str] = set()
    counts: dict[str, int] = {}
    for raw in HEADING_RE.findall(text):
        base = slugify(raw)
        seen = counts.get(base, 0)
        counts[base] = seen + 1
        found.add(base if seen == 0 else f"{base}-{seen}")
    return found


def markdown_files(root: Path) -> list[Path]:
    """List checked Markdown files below ``root``."""
    return sorted(
        path
        for path in root.rglob("*.md")
        if not SKIP_DIRS.intersection(path.relative_to(root).parts)
        and path.name != "pull_request_template.md"
        and path.name != "readme-template.md"
    )


def _check_one_target(
    source: Path, raw_target: str, cache: dict[Path, set[str]]
) -> str | None:
    """Validate one relative link target; return an error message or None."""
    if raw_target.startswith(SCHEMES) or "{{" in raw_target:
        return None
    path_part, _, fragment = unquote(raw_target).partition("#")
    target = (source.parent / path_part).resolve() if path_part else source
    if not target.exists():
        return f"{source}: broken link to '{raw_target}'"
    if fragment and target.is_file() and target.suffix.lower() == ".md":
        known = cache.setdefault(target, anchors_in(target))
        if fragment.lower() not in known:
            return f"{source}: missing anchor '#{fragment}' in {target.name}"
    return None


def check_markdown_links(root: Path) -> list[str]:
    """Return every broken relative link or anchor under ``root``."""
    errors: list[str] = []
    cache: dict[Path, set[str]] = {}
    for path in markdown_files(root):
        stripped = INLINE_CODE_RE.sub(
            "", FENCE_RE.sub("", path.read_text(encoding="utf-8"))
        )
        for target in LINK_RE.findall(stripped):
            problem = _check_one_target(path, target, cache)
            if problem:
                errors.append(problem)
    return errors


def check_html_footers(html_dir: Path) -> list[str]:
    """Verify every built HTML page carries the required author link."""
    pages = [
        page
        for page in sorted(html_dir.rglob("*.html"))
        if "<body" in page.read_text(encoding="utf-8", errors="replace")
    ]
    if not pages:
        return [f"{html_dir}: no HTML pages found"]
    return [
        f"{page.relative_to(html_dir)}: missing required author link"
        for page in pages
        if AUTHOR_LINK
        not in page.read_text(encoding="utf-8", errors="replace")
    ]


def main(argv: list[str] | None = None) -> int:
    """Run Markdown link checks and optional built-HTML footer checks."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--html-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    errors = check_markdown_links(args.root.resolve())
    if args.html_dir is not None:
        errors.extend(check_html_footers(args.html_dir.resolve()))
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if errors:
        return 1
    print("OK: links and author footers verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
