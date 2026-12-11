#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Generate the manpage and shell completions from pain001-mcp's parser.

Derives ``build/man/pain001-mcp.1`` and ``bash``, ``zsh`` and ``fish``
completions directly from :func:`pain001_mcp._cli.add_arguments` so
documentation and tab completion never drift from ``--help``.
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pain001_mcp import __version__, _cli  # noqa: E402

PROG = "pain001-mcp"


def build_cli_parser() -> argparse.ArgumentParser:
    """Build the exact ArgumentParser used by :func:`pain001_mcp._cli.serve`."""
    parser = argparse.ArgumentParser(
        prog=PROG,
        description=f"{PROG} {__version__}: an MCP server. Speaks stdio by default.",
    )
    parser.add_argument(
        "--version", action="version", version=f"{PROG} {__version__}"
    )
    _cli.add_arguments(parser)
    return parser


def _man_date() -> str:
    """Return a deterministic YYYY-MM-DD date from SOURCE_DATE_EPOCH."""
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch and epoch.isdigit():
        return datetime.fromtimestamp(int(epoch), tz=UTC).strftime("%Y-%m-%d")
    return "2026-12-11"


def _escape_man(text: str) -> str:
    """Escape backslashes and leading hyphens for troff output."""
    return text.replace("\\", "\\\\").replace("-", "\\-")


def _option_blocks(parser: argparse.ArgumentParser) -> list[str]:
    """Render troff .TP option entries from an ArgumentParser."""
    blocks: list[str] = []
    for action in parser._actions:
        if not action.option_strings:
            continue
        flags = ", ".join(
            f"\\fB{_escape_man(s)}\\fR" for s in action.option_strings
        )
        if action.choices:
            choices = "|".join(_escape_man(str(c)) for c in action.choices)
            flags = f"{flags} \\fI{choices}\\fR"
        elif action.nargs != 0:
            meta = _escape_man((action.dest or "VALUE").upper())
            flags = f"{flags} \\fI{meta}\\fR"
        help_text = _escape_man(action.help or "")
        blocks.extend([".TP", flags, help_text])
    return blocks


def render_manpage(parser: argparse.ArgumentParser) -> str:
    """Return the complete troff source for pain001-mcp(1)."""
    lines = [
        f'.TH "PAIN001-MCP" "1" "{_man_date()}" '
        f'"{PROG} {__version__}" "User Commands"',
        ".SH NAME",
        f"{_escape_man(PROG)} \\- Model Context Protocol server for ISO 20022 pain.001 payment files",
        ".SH SYNOPSIS",
        f".B {_escape_man(PROG)}",
        "[\\fB\\-\\-transport\\fR \\fIstdio|streamable\\-http|sse\\fR]",
        "[\\fB\\-\\-host\\fR \\fIHOST\\fR]",
        "[\\fB\\-\\-port\\fR \\fIPORT\\fR]",
        ".SH DESCRIPTION",
        _escape_man(parser.description or ""),
        ".SH OPTIONS",
        *_option_blocks(parser),
        ".SH ENVIRONMENT",
        ".TP",
        "\\fBPAIN001_MCP_OUTPUT_DIR\\fR",
        "Directory inside which commit_payment_batch confines new .xml writes.",
        ".SH AUTHORS",
        "Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>.",
    ]
    return "\n".join(lines) + "\n"


def render_bash(parser: argparse.ArgumentParser) -> str:
    """Return a bash-completion script derived from parser actions."""
    opts: list[str] = []
    choice_cases: list[str] = []
    for action in parser._actions:
        opts.extend(action.option_strings)
        if action.choices:
            joined = " ".join(str(c) for c in action.choices)
            flags = "|".join(action.option_strings)
            choice_cases.append(
                f'    {flags}) COMPREPLY=( $(compgen -W "{joined}" -- "$cur") ); return 0 ;;'
            )
    all_opts = " ".join(opts)
    cases = "\n".join(choice_cases)
    return (
        "# SPDX-License-Identifier: Apache-2.0 OR MIT\n"
        "_pain001_mcp() {\n"
        '  local cur prev="${COMP_WORDS[COMP_CWORD-1]}"\n'
        '  cur="${COMP_WORDS[COMP_CWORD]}"\n'
        '  case "$prev" in\n'
        f"{cases}\n"
        "  esac\n"
        f'  COMPREPLY=( $(compgen -W "{all_opts}" -- "$cur") )\n'
        "}\n"
        f"complete -F _pain001_mcp {PROG}\n"
    )


def render_zsh(parser: argparse.ArgumentParser) -> str:
    """Return a zsh compdef completion script derived from parser actions."""
    specs: list[str] = []
    for action in parser._actions:
        if not action.option_strings:
            continue
        flag = action.option_strings[-1]
        desc = (
            (action.help or "")
            .replace("[", "\\[")
            .replace("]", "\\]")
            .replace("'", "")
        )
        if action.choices:
            choices = " ".join(str(c) for c in action.choices)
            specs.append(f"  '{flag}[{desc}]:value:({choices})'")
        elif action.nargs != 0:
            specs.append(f"  '{flag}[{desc}]:{action.dest}:'")
        else:
            specs.append(f"  '{flag}[{desc}]'")
    joined = " \\\n".join(specs)
    return (
        f"#compdef {PROG}\n"
        "# SPDX-License-Identifier: Apache-2.0 OR MIT\n"
        f"_arguments \\\n{joined}\n"
    )


def _fish_flag_args(action: argparse.Action) -> list[str]:
    """Return fish -s / -l / -r / -a arguments for one argparse Action."""
    longs = [s[2:] for s in action.option_strings if s.startswith("--")]
    shorts = [s[1:] for s in action.option_strings if not s.startswith("--")]
    parts: list[str] = []
    if shorts:
        parts.append(f"-s {shorts[0]}")
    if longs:
        parts.append(f"-l {longs[0]}")
    if action.choices:
        choices = " ".join(str(c) for c in action.choices)
        parts.append(f"-r -f -a '{choices}'")
    elif action.nargs != 0:
        parts.append("-r")
    return parts


def render_fish(parser: argparse.ArgumentParser) -> str:
    """Return a fish completion script derived from parser actions."""
    lines = ["# SPDX-License-Identifier: Apache-2.0 OR MIT"]
    for action in parser._actions:
        if not action.option_strings:
            continue
        desc = (action.help or "").replace("'", "")
        flags = " ".join(_fish_flag_args(action))
        lines.append(f"complete -c {PROG} {flags} -d '{desc}'")
    return "\n".join(lines) + "\n"


def write_outputs(out_dir: Path, do_man: bool, do_completions: bool) -> None:
    """Write the requested generated files under ``out_dir``."""
    parser = build_cli_parser()
    if do_man:
        man_dir = out_dir / "man"
        man_dir.mkdir(parents=True, exist_ok=True)
        (man_dir / f"{PROG}.1").write_text(
            render_manpage(parser), encoding="utf-8"
        )
    if do_completions:
        comp_dir = out_dir / "completions"
        comp_dir.mkdir(parents=True, exist_ok=True)
        (comp_dir / f"{PROG}.bash").write_text(
            render_bash(parser), encoding="utf-8"
        )
        (comp_dir / f"_{PROG}").write_text(
            render_zsh(parser), encoding="utf-8"
        )
        (comp_dir / f"{PROG}.fish").write_text(
            render_fish(parser), encoding="utf-8"
        )


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for manpage and completion generation."""
    cli = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    cli.add_argument("--out-dir", type=Path, default=ROOT / "build")
    cli.add_argument("--man", action="store_true", help="write manpage only")
    cli.add_argument(
        "--completions", action="store_true", help="write completions only"
    )
    args = cli.parse_args(argv)
    both = not args.man and not args.completions
    write_outputs(
        args.out_dir,
        do_man=args.man or both,
        do_completions=args.completions or both,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
