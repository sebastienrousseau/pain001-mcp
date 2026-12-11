#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Enforce the non-increasing dependency baseline (AGENTS.md section 11.4).

Reads ``pyproject.toml`` and ``poetry.lock`` with Python's standard-library
:mod:`tomllib` and checks them against ``dependency-baseline.json``:

* No new direct runtime or dev dependency may appear without explicit
  maintainer approval and a baseline update.
* The total locked package count in ``poetry.lock`` may only stay equal or
  shrink; when it shrinks, ``--update`` locks in the lower ceiling.
"""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "dependency-baseline.json"


def collect_dependencies(root: Path = ROOT) -> dict[str, Any]:
    """Read direct and locked dependency counts from ``root``."""
    with (root / "pyproject.toml").open("rb") as fh:
        pyproject = tomllib.load(fh)
    poetry = pyproject.get("tool", {}).get("poetry", {})
    runtime = sorted(
        name for name in poetry.get("dependencies", {}) if name != "python"
    )
    dev_deps: set[str] = set()
    for group in poetry.get("group", {}).values():
        dev_deps.update(group.get("dependencies", {}))
    with (root / "poetry.lock").open("rb") as fh:
        lock = tomllib.load(fh)
    locked = sorted({pkg["name"].lower() for pkg in lock.get("package", [])})
    return {
        "direct_runtime_count": len(runtime),
        "direct_runtime": runtime,
        "direct_dev_count": len(dev_deps),
        "direct_dev": sorted(dev_deps),
        "locked_total_count": len(locked),
    }


def compare_dependencies(
    recorded: dict[str, Any], current: dict[str, Any]
) -> list[str]:
    """Return every violation of the non-increasing dependency baseline."""
    problems: list[str] = []
    added_rt = sorted(
        set(current["direct_runtime"]) - set(recorded["direct_runtime"])
    )
    if added_rt:
        problems.append(f"unapproved direct runtime dependencies: {added_rt}")
    added_dev = sorted(
        set(current["direct_dev"]) - set(recorded["direct_dev"])
    )
    if added_dev:
        problems.append(f"unapproved direct dev dependencies: {added_dev}")
    now_locked = current["locked_total_count"]
    max_locked = recorded["locked_total_count"]
    if now_locked > max_locked:
        problems.append(
            f"locked package count grew from {max_locked} to {now_locked}"
        )
    elif now_locked < max_locked:
        problems.append(
            f"locked package count shrank from {max_locked} to {now_locked}; "
            "run scripts/check_dependencies.py --update to lock in the gain"
        )
    return problems


def main(argv: list[str] | None = None) -> int:
    """Compare current manifest and lockfile against dependency-baseline.json."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--baseline", type=Path, default=BASELINE)
    parser.add_argument("--update", action="store_true")
    args = parser.parse_args(argv)

    current = collect_dependencies(args.root.resolve())
    if args.update:
        args.baseline.write_text(
            json.dumps(current, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        print(f"wrote {args.baseline}")
        return 0
    if not args.baseline.is_file():
        print(f"ERROR: missing {args.baseline}", file=sys.stderr)
        return 1
    recorded = json.loads(args.baseline.read_text(encoding="utf-8"))
    problems = compare_dependencies(recorded, current)
    for problem in problems:
        print(f"ERROR: {problem}", file=sys.stderr)
    if problems:
        return 1
    print(
        f"OK: dependency baseline held "
        f"({current['direct_runtime_count']} runtime, "
        f"{current['locked_total_count']} locked)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
