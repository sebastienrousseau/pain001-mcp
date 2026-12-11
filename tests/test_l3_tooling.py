# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Tests for the standard-library L3 compliance tooling and manifests."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load_script(name: str) -> ModuleType:
    path = ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_script_{name}", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_gen_cli_docs_writes_manpage_and_completions(tmp_path: Path) -> None:
    """gen_cli_docs generates pain001-mcp.1 and bash/zsh/fish completions."""
    gen = _load_script("gen_cli_docs")
    assert gen.main(["--out-dir", str(tmp_path)]) == 0
    man = (tmp_path / "man" / "pain001-mcp.1").read_text(encoding="utf-8")
    assert ".TH" in man
    assert "streamable\\-http" in man
    assert "PAIN001_MCP_OUTPUT_DIR" in man
    bash = (tmp_path / "completions" / "pain001-mcp.bash").read_text(
        encoding="utf-8"
    )
    zsh = (tmp_path / "completions" / "_pain001-mcp").read_text(
        encoding="utf-8"
    )
    fish = (tmp_path / "completions" / "pain001-mcp.fish").read_text(
        encoding="utf-8"
    )
    assert "--transport" in bash and "streamable-http" in bash
    assert "#compdef pain001-mcp" in zsh and "--transport" in zsh
    assert "complete -c pain001-mcp" in fish and "streamable-http" in fish


def test_check_api_passes_and_detects_breakage(tmp_path: Path) -> None:
    """check_api accepts the committed baseline and flags breaking changes."""
    api = _load_script("check_api")
    assert api.main([]) == 0
    old = {
        "package": "pain001_mcp",
        "exports": {
            "fn_a": {
                "kind": "function",
                "parameters": [
                    {"name": "x", "required": True},
                    {"name": "y", "required": False},
                ],
            },
            "removed_fn": {"kind": "function", "parameters": []},
        },
    }
    new = {
        "package": "pain001_mcp",
        "exports": {
            "fn_a": {
                "kind": "function",
                "parameters": [
                    {"name": "y", "required": True},
                    {"name": "z", "required": True},
                ],
            },
        },
    }
    problems = api.diff_api(old, new)
    assert "removed public export 'removed_fn'" in problems
    assert "fn_a: removed parameter 'x'" in problems
    assert "fn_a: optional parameter 'y' became required" in problems
    assert "fn_a: added required parameter 'z'" in problems


def test_check_dependencies_holds_baseline() -> None:
    """check_dependencies accepts the current lockfile and rejects growth."""
    deps = _load_script("check_dependencies")
    assert deps.main([]) == 0
    current = deps.collect_dependencies(ROOT)
    grown = {
        **current,
        "locked_total_count": current["locked_total_count"] + 1,
    }
    assert any(
        "grew" in msg for msg in deps.compare_dependencies(current, grown)
    )
    shrunk = {
        **current,
        "locked_total_count": current["locked_total_count"] - 1,
    }
    assert any(
        "shrank" in msg for msg in deps.compare_dependencies(current, shrunk)
    )


def test_check_links_validates_repo_and_detects_bad_links(
    tmp_path: Path,
) -> None:
    """check_links passes on the repo and flags broken links/footers."""
    links = _load_script("check_links")
    assert links.main([]) == 0

    (tmp_path / "doc.md").write_text(
        "# Heading\n\nSee [missing](nope.md) and [bad anchor](#nope).\n",
        encoding="utf-8",
    )
    errs = links.check_markdown_links(tmp_path)
    assert len(errs) == 2

    html_dir = tmp_path / "html"
    html_dir.mkdir()
    (html_dir / "index.html").write_text(
        "<html><body><p>no link</p></body></html>", encoding="utf-8"
    )
    assert links.check_html_footers(html_dir)
    (html_dir / "index.html").write_text(
        f"<html><body><footer>© 2026 {links.AUTHOR_LINK}</footer></body></html>",
        encoding="utf-8",
    )
    assert links.check_html_footers(html_dir) == []


def test_replay_fuzz_corpus_passes() -> None:
    """Every committed seed in fuzz/corpus replays cleanly."""
    replay = _load_script("replay_fuzz_corpus")
    assert replay.main([]) == 0


@pytest.mark.parametrize(
    "rel_path",
    [
        ".compliance.yml",
        "DEPRECATIONS.md",
        "GNUmakefile",
        "dependency-baseline.json",
        "docs/MIGRATION.md",
        "docs/packaging.md",
        "pkg/README.md",
        "pkg/VERIFY.md",
        ".clusterfuzzlite/Dockerfile",
        ".clusterfuzzlite/build.sh",
        ".clusterfuzzlite/project.yaml",
        ".github/workflows/cflite-pr.yml",
    ],
)
def test_l3_required_files_exist(rel_path: str) -> None:
    """Every L3 compliance artifact is present and non-empty."""
    path = ROOT / rel_path
    assert path.is_file(), rel_path
    assert path.stat().st_size > 0, rel_path
