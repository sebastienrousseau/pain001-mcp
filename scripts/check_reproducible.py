#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Verify reproducible wheel and sdist builds under SOURCE_DATE_EPOCH.

Builds distributions twice into clean directories with identical
``SOURCE_DATE_EPOCH`` and ``PYTHONHASHSEED=0`` and asserts byte-identical
SHA-256 digests across both runs.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _epoch(root: Path) -> str:
    """Determine SOURCE_DATE_EPOCH from environment or HEAD commit timestamp."""
    configured = os.environ.get("SOURCE_DATE_EPOCH")
    if configured and configured.isdigit():
        return configured
    git = shutil.which("git") or "git"
    res = subprocess.run(
        [git, "-C", str(root), "log", "-1", "--format=%ct"],
        capture_output=True,
        text=True,
        check=False,
    )
    stamp = res.stdout.strip()
    return stamp if res.returncode == 0 and stamp.isdigit() else "1700000000"


def _sha256_tree(directory: Path) -> dict[str, str]:
    """Compute SHA-256 digests keyed by filename for artifacts in directory."""
    digests: dict[str, str] = {}
    for artifact in sorted(directory.iterdir()):
        if artifact.is_file():
            digests[artifact.name] = hashlib.sha256(
                artifact.read_bytes()
            ).hexdigest()
    return digests


def _build_once(root: Path, out_dir: Path, env: dict[str, str]) -> None:
    """Build wheel (and sdist when Poetry is available) into ``out_dir``."""
    out_dir.mkdir(parents=True, exist_ok=True)
    poetry = shutil.which("poetry")
    if poetry:
        cmd = [poetry, "build", "--output", str(out_dir)]
    else:
        cmd = [
            sys.executable,
            "-m",
            "pip",
            "wheel",
            "--no-deps",
            "--wheel-dir",
            str(out_dir),
            str(root),
        ]
    res = subprocess.run(
        cmd,
        cwd=str(root),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or res.stdout.strip())


def verify_reproducible(
    root: Path = ROOT, work_dir: Path | None = None
) -> int:
    """Run two isolated builds and compare their SHA-256 maps."""
    base = (work_dir or root / "build" / "reproducible").resolve()
    dir_a, dir_b = base / "run-a", base / "run-b"
    shutil.rmtree(base, ignore_errors=True)
    env = {
        **os.environ,
        "SOURCE_DATE_EPOCH": _epoch(root),
        "PYTHONHASHSEED": "0",
        "POETRY_CONFIG_DIR": os.environ.get(
            "POETRY_CONFIG_DIR", "/tmp/pypoetry"
        ),
        "POETRY_CACHE_DIR": os.environ.get(
            "POETRY_CACHE_DIR", "/tmp/pypoetry-cache"
        ),
    }
    _build_once(root, dir_a, env)
    _build_once(root, dir_b, env)
    digests_a = _sha256_tree(dir_a)
    digests_b = _sha256_tree(dir_b)
    if not digests_a or digests_a != digests_b:
        print(
            f"ERROR: build mismatch:\n  A={digests_a}\n  B={digests_b}",
            file=sys.stderr,
        )
        return 1
    for name, digest in digests_a.items():
        print(f"  {digest}  {name}")
    print("OK: reproducible build verified (byte-identical artifacts)")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for reproducible build verification."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--work-dir", type=Path, default=None)
    args = parser.parse_args(argv)
    return verify_reproducible(args.root.resolve(), args.work_dir)


if __name__ == "__main__":
    raise SystemExit(main())
