#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Stdlib AST public-API breakage checker (in-house griffe equivalent).

Extracts the public symbols exported by ``pain001_mcp`` and
``pain001_mcp.server`` (function names, async flag, parameter names and
whether each parameter is required) using Python's :mod:`ast` module, and
compares them against ``scripts/api_baseline.json``. Removing an exported
symbol, removing/renaming a parameter, or turning an optional parameter
into a required one fails the check until intentionally reviewed and
updated with ``--update``.
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PKG_DIR = ROOT / "pain001_mcp"
BASELINE = ROOT / "scripts" / "api_baseline.json"


def _parse_module(path: Path) -> ast.Module:
    """Parse one Python source file into an AST."""
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def _func_signature(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
) -> dict[str, Any]:
    """Return a JSON-serializable signature record for a function AST node."""
    pos_args = [arg.arg for arg in node.args.args]
    n_defaults = len(node.args.defaults)
    req_cutoff = len(pos_args) - n_defaults
    params = [
        {"name": name, "required": idx < req_cutoff}
        for idx, name in enumerate(pos_args)
    ]
    for kw_arg, kw_def in zip(
        node.args.kwonlyargs, node.args.kw_defaults, strict=True
    ):
        params.append({"name": kw_arg.arg, "required": kw_def is None})
    return {
        "kind": (
            "async_function"
            if isinstance(node, ast.AsyncFunctionDef)
            else "function"
        ),
        "parameters": params,
    }


def _all_definitions(pkg_dir: Path) -> dict[str, dict[str, Any]]:
    """Collect top-level function definitions across ``pain001_mcp/*.py``."""
    defs: dict[str, dict[str, Any]] = {}
    for path in sorted(pkg_dir.glob("*.py")):
        tree = _parse_module(path)
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not node.name.startswith("_"):
                    defs[node.name] = _func_signature(node)
    return defs


def _string_list(value: ast.expr) -> list[str]:
    """Extract constant string elements from an AST List or Tuple node."""
    if not isinstance(value, (ast.List, ast.Tuple)):
        return []
    return sorted(
        elt.value
        for elt in value.elts
        if isinstance(elt, ast.Constant) and isinstance(elt.value, str)
    )


def _exported_names(server_path: Path) -> list[str]:
    """Read ``__all__`` from ``pain001_mcp/server.py`` via AST."""
    tree = _parse_module(server_path)
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        names = [t.id for t in node.targets if isinstance(t, ast.Name)]
        if "__all__" in names:
            return _string_list(node.value)
    return []


def collect_api(pkg_dir: Path = PKG_DIR) -> dict[str, Any]:
    """Build the full public-API snapshot for ``pain001_mcp``."""
    defs = _all_definitions(pkg_dir)
    exports = _exported_names(pkg_dir / "server.py")
    symbols: dict[str, dict[str, Any]] = {}
    for name in exports:
        symbols[name] = defs.get(name, {"kind": "object", "parameters": []})
    return {"package": "pain001_mcp", "exports": symbols}


def _order_changed(
    old_params: list[dict[str, Any]], new_params: list[dict[str, Any]]
) -> bool:
    """Whether shared parameters changed relative positional order."""
    old_names = [p["name"] for p in old_params]
    new_names = [p["name"] for p in new_params]
    shared_old = [name for name in old_names if name in set(new_names)]
    shared_new = [name for name in new_names if name in set(old_names)]
    return shared_old != shared_new


def _added_required(
    symbol: str,
    old_names: set[str],
    new_params: list[dict[str, Any]],
) -> list[str]:
    """Report newly introduced parameters that have no default value."""
    return [
        f"{symbol}: added required parameter '{new_p['name']}'"
        for new_p in new_params
        if new_p["name"] not in old_names and new_p["required"]
    ]


def _param_breakages(
    symbol: str,
    old_params: list[dict[str, Any]],
    new_params: list[dict[str, Any]],
) -> list[str]:
    """Check one function's parameter list for breaking removals or requirements."""
    problems: list[str] = []
    if _order_changed(old_params, new_params):
        problems.append(f"{symbol}: parameter order changed")
    new_by_name = {p["name"]: p for p in new_params}
    for old_p in old_params:
        target = new_by_name.get(old_p["name"])
        if target is None:
            problems.append(f"{symbol}: removed parameter '{old_p['name']}'")
        elif not old_p["required"] and target["required"]:
            problems.append(
                f"{symbol}: optional parameter '{old_p['name']}' became required"
            )
    old_names = {p["name"] for p in old_params}
    problems.extend(_added_required(symbol, old_names, new_params))
    return problems


def diff_api(old: dict[str, Any], new: dict[str, Any]) -> list[str]:
    """Return every breaking API difference between ``old`` and ``new``."""
    problems: list[str] = []
    old_exports: dict[str, Any] = old.get("exports", {})
    new_exports: dict[str, Any] = new.get("exports", {})
    for name, old_meta in sorted(old_exports.items()):
        if name not in new_exports:
            problems.append(f"removed public export '{name}'")
            continue
        new_meta = new_exports[name]
        if old_meta["kind"] != new_meta["kind"]:
            problems.append(
                f"{name}: kind changed from {old_meta['kind']} to {new_meta['kind']}"
            )
            continue
        problems.extend(
            _param_breakages(
                name, old_meta["parameters"], new_meta["parameters"]
            )
        )
    return problems


def main(argv: list[str] | None = None) -> int:
    """Check current public API against ``scripts/api_baseline.json``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--baseline", type=Path, default=BASELINE)
    parser.add_argument("--update", action="store_true")
    args = parser.parse_args(argv)

    current = collect_api(PKG_DIR)
    if args.update:
        args.baseline.write_text(
            json.dumps(current, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        print(f"wrote {args.baseline}")
        return 0
    if not args.baseline.is_file():
        print(f"ERROR: missing API baseline {args.baseline}", file=sys.stderr)
        return 1
    recorded = json.loads(args.baseline.read_text(encoding="utf-8"))
    problems = diff_api(recorded, current)
    for problem in problems:
        print(f"ERROR: API breakage: {problem}", file=sys.stderr)
    if problems:
        return 1
    print(f"OK: public API compatible ({len(current['exports'])} exports)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
