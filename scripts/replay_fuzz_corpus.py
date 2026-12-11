#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Replay every committed seed and regression input in ``fuzz/corpus/``.

Uses ``atheris`` when installed (Linux x86_64) and falls back to a
deterministic standard-library ``FuzzedDataProvider`` stand-in on other
platforms so ``make check`` replays the full corpus everywhere.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import random
import sys
import types
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "fuzz" / "fuzz_tools.py"
CORPUS = ROOT / "fuzz" / "corpus"


class _StdlibProvider:
    """Deterministic FuzzedDataProvider subset backed by random.Random."""

    def __init__(self, data: bytes) -> None:
        self._rng = random.Random(data)

    def ConsumeIntInRange(self, low: int, high: int) -> int:
        return self._rng.randint(low, high)

    def ConsumeInt(self, size: int) -> int:
        bound = 2 ** (8 * size - 1)
        return self._rng.randint(-bound, bound - 1)

    def ConsumeBool(self) -> bool:
        return self._rng.random() < 0.5

    def ConsumeUnicodeNoSurrogates(self, count: int) -> str:
        length = self._rng.randint(0, count)
        points = [self._rng.choice((0x20, 0x7E, 0xE9, 0x2603, 0x0))]
        points += [self._rng.randint(0x20, 0x2FFF) for _ in range(length)]
        return "".join(chr(p) for p in points if not 0xD800 <= p <= 0xDFFF)

    def PickValueInList(self, values: list[object]) -> object:
        return self._rng.choice(values)


@contextlib.contextmanager
def _noop_instrument() -> Iterator[None]:
    yield


def load_harness(harness_path: Path = HARNESS) -> types.ModuleType:
    """Import ``fuzz/fuzz_tools.py``, installing a stub if Atheris is absent."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    if importlib.util.find_spec("atheris") is None:
        stub = types.ModuleType("atheris")
        stub.FuzzedDataProvider = _StdlibProvider  # type: ignore[attr-defined]
        stub.instrument_imports = _noop_instrument  # type: ignore[attr-defined]
        sys.modules["atheris"] = stub
    spec = importlib.util.spec_from_file_location(
        "fuzz_tools_replay", harness_path
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {harness_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def replay_corpus(corpus_dir: Path = CORPUS) -> int:
    """Replay every seed file under ``corpus_dir`` through ``test_one_input``."""
    seeds = (
        sorted(p for p in corpus_dir.iterdir() if p.is_file())
        if corpus_dir.is_dir()
        else []
    )
    if not seeds:
        print(f"ERROR: no seed files found in {corpus_dir}", file=sys.stderr)
        return 1
    harness = load_harness()
    for seed in seeds:
        harness.test_one_input(seed.read_bytes())
    print(f"OK: replayed {len(seeds)} fuzz corpus seeds without crash")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for seed-corpus replay."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--corpus", type=Path, default=CORPUS)
    args = parser.parse_args(argv)
    return replay_corpus(args.corpus.resolve())


if __name__ == "__main__":
    raise SystemExit(main())
