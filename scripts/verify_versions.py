#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Verify that the pain001-mcp package version is in lockstep everywhere.

Single source of truth: ``pain001_mcp.__version__``. This script reads
that value, then asserts the same string appears in:

* ``pyproject.toml`` (``[tool.poetry] version = "..."``)
* ``CHANGELOG.md`` (an ``[X.Y.Z]`` heading for the current version)
* ``CITATION.cff`` (``version: "X.Y.Z"``)
* ``glama.json`` (``version`` and the Docker tag in ``installation.docker``);
  the Glama directory reads this file, and it sat at 0.0.57 for thirteen
  releases before this check existed
* ``server.json`` (``version`` and ``packages[0].version``, the MCP
  registry manifest; the publish workflow re-stamps it from the tag, but
  the committed file should not lie)
* ``pkg/`` recipes (``rpm``, ``brew``, ``nix``, ``aur``) when present

Exit status 0 on agreement, 1 otherwise. Wire this into the release
flow so a missed bump cannot slip through.

Usage:
    python scripts/verify_versions.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PKG_PATTERNS: tuple[tuple[str, str], ...] = (
    ("pkg/rpm/pain001-mcp.spec", r"(?m)^Version:\s*(\S+)"),
    ("pkg/brew/pain001-mcp.rb", r'(?m)^\s*version\s+"([^"]+)"'),
    ("pkg/nix/package.nix", r'(?m)^\s*version\s*=\s*"([^"]+)"'),
    ("pkg/aur/PKGBUILD", r"(?m)^pkgver=(\S+)"),
)


def _package_version() -> str:
    sys.path.insert(0, str(ROOT))
    import pain001_mcp  # noqa: E402  (path-dependent import)

    return pain001_mcp.__version__


def _pyproject_version() -> str:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    if not match:
        raise RuntimeError("pyproject.toml has no version field")
    return match.group(1)


def _citation_version() -> str:
    text = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    match = re.search(r'^version:\s*"([^"]+)"', text, re.MULTILINE)
    return match.group(1) if match else ""


def _changelog_versions() -> set[str]:
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    return set(re.findall(r"^## \[(\d+\.\d+\.\d+)\]", text, re.MULTILINE))


def _glama_versions() -> tuple[str, str]:
    data = json.loads((ROOT / "glama.json").read_text(encoding="utf-8"))
    docker = str(data.get("installation", {}).get("docker", ""))
    tag = docker.rsplit(":", 1)[-1] if ":" in docker else ""
    return str(data.get("version", "")), tag


def _server_json_versions() -> tuple[str, str]:
    data = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
    desc = data.get("description", "")
    if len(desc) > 100:
        raise ValueError(
            f"server.json description length ({len(desc)}) exceeds the MCP Registry limit of 100 characters"
        )
    pkgs = data.get("packages") or [{}]
    return str(data.get("version", "")), str(pkgs[0].get("version", ""))


def _pkg_mismatches(expected: str) -> list[str]:
    mismatches: list[str] = []
    for rel_path, pattern in PKG_PATTERNS:
        path = ROOT / rel_path
        if not path.is_file():
            continue
        match = re.search(pattern, path.read_text(encoding="utf-8"))
        actual = match.group(1) if match else ""
        if actual != expected:
            mismatches.append(f"{rel_path}={actual!r}")
    return mismatches


def main() -> int:
    """Compare versions across the package metadata, manifests and changelog."""
    pkg = _package_version()
    pp = _pyproject_version()
    citation = _citation_version()
    changelog = _changelog_versions()
    glama_version, glama_docker = _glama_versions()
    server_version, server_pkg = _server_json_versions()
    print(f"  pain001_mcp.__version__   = {pkg}")
    print(f"  pyproject.toml version    = {pp}")
    print(f"  CITATION.cff version      = {citation}")
    print(f"  CHANGELOG.md headings     = {sorted(changelog) or '(none)'}")
    print(
        f"  glama.json version        = {glama_version} (docker tag {glama_docker})"
    )
    print(
        f"  server.json version       = {server_version} (package {server_pkg})"
    )
    checks = [
        (pkg == pp, "__version__ does not match pyproject.toml"),
        (pkg == citation, "CITATION.cff version does not match"),
        (pkg in changelog, f"CHANGELOG.md has no [{pkg}] heading"),
        (
            glama_version == pkg and glama_docker == pkg,
            "glama.json version or Docker tag does not match",
        ),
        (
            server_version == pkg and server_pkg == pkg,
            "server.json version does not match",
        ),
    ]
    for ok, err in checks:
        if not ok:
            print(f"ERROR: {err}")
            return 1
    pkg_errors = _pkg_mismatches(pkg)
    if pkg_errors:
        print("ERROR: pkg/ recipe version mismatch:", ", ".join(pkg_errors))
        return 1
    print("OK: every source agrees on", pkg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
