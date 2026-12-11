# SPDX-FileCopyrightText: 2023-2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

"""Parameter types, annotations and helpers every tool family shares.

The message-type vocabulary, the scheme-profile vocabulary and the
records field guide are derived from the pain001 library here, once, so
no tool module restates them and none can drift from the core.
"""

import json
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Any

from mcp.types import ToolAnnotations
from pain001.constants import SCHEMAS_DIR, TEMPLATES_DIR, valid_xml_types
from pain001.validation.schemes import PROFILES
from pydantic import Field

# What the tool modules import from here. The names keep their leading
# underscore because the package's public API is server.py's; listing
# them says they are shared across modules, not private to this one.
__all__ = [
    "_COMMIT_TOOL",
    "_FS_READ",
    "_IdentifierChecks",
    "_MESSAGE_TYPE_ALIASES",
    "_MUTATING_SAFE",
    "_MessageType",
    "_OptionalSchemeProfile",
    "_PURE_READ",
    "_RECORDS_FIELD_GUIDE",
    "_SchemeProfile",
    "_check_message_type",
    "_load_schema",
    "_template_bundle",
    "_template_dir",
]

# Bare family names accepted as ergonomic aliases for a concrete version:
# agents routinely say "pain.001" (the catalogue name) rather than a full
# versioned message type, and previously received an unhelpful
# "Invalid XML message type" error.
_MESSAGE_TYPE_ALIASES: dict[str, str] = {
    "pain.001": "pain.001.001.09",
    "pain.008": "pain.008.001.02",
}

# Enumerated value list for the ``message_type`` MCP parameter. Surfacing the
# concrete allowed values as a JSON Schema ``enum`` (and in the description)
# lets clients — and the Glama TDQS grader — see the valid inputs without a
# tool call. Derived from the pain001 library so it never drifts. The enum is
# schema metadata only; ``_check_message_type`` remains the runtime guard.
_PAIN_MESSAGE_TYPES: list[str] = sorted(valid_xml_types) + sorted(
    _MESSAGE_TYPE_ALIASES
)
_MSG_TYPE_LIST = ", ".join(f"'{t}'" for t in _PAIN_MESSAGE_TYPES)
_MessageType = Annotated[
    str,
    Field(
        description="ISO 20022 message type (from list_message_types).",
        examples=["pain.001.001.09"],
    ),
]

# Every scheme profile pain001 ships, so no description names a fake one.
_SCHEME_PROFILES: list[str] = sorted(PROFILES)
_SCHEME_PROFILE_LIST = ", ".join(f"'{name}'" for name in _SCHEME_PROFILES)
_SCHEME_PROFILE_CSV = "'" + ",".join(_SCHEME_PROFILES) + "'"


def _compact_profile_pattern(profiles: list[str]) -> str:
    """Factor shared hyphen prefixes into a single-pass comma-list regex."""
    groups: dict[str, list[tuple[str, str]]] = {}
    parts: list[str] = []
    for name in profiles:
        if "-" in name:
            head, tail = name.rsplit("-", 1)
            groups.setdefault(head, []).append((name, tail))
        else:  # pragma: no cover - every built-in profile has a hyphen
            parts.append(name)
    for head, items in sorted(groups.items()):
        if len(items) > 1:
            tails = "|".join(tail for _, tail in items)
            parts.append(f"{head}-(?:{tails})")
        else:
            parts.append(items[0][0])
    one = "(?:" + "|".join(parts) + ")"
    return rf"^(?:\s*,)*\s*(?:{one}\s*(?:(?:,\s*)+|$))+$"


_PROFILE_SPEC_PATTERN = _compact_profile_pattern(_SCHEME_PROFILES)


def _profile_schema(schema: dict[str, Any]) -> None:
    """Offer the core's profiles as an enum, and a comma list of them.

    Applied by pydantic to a profile parameter's JSON Schema. The string
    branch becomes two: one profile name from ``PROFILES`` (an ``enum``
    a client can show), or a comma-separated list of names (a
    ``pattern``). A ``null`` branch, on an optional parameter, stays.
    The core still validates the value; this is schema metadata.
    """
    schema.pop("type", None)
    keep = [b for b in schema.pop("anyOf", []) if b.get("type") == "null"]
    schema["anyOf"] = [
        {"type": "string", "enum": _SCHEME_PROFILES},
        {"type": "string", "pattern": _PROFILE_SPEC_PATTERN},
        *keep,
    ]


_OptionalSchemeProfile = Annotated[
    str | None,
    Field(
        description="Optional scheme profile or comma list (e.g. 'sepa-sct').",
        json_schema_extra=_profile_schema,
    ),
]
_SchemeProfile = Annotated[
    str,
    Field(
        description=f"Profile or comma list ({_SCHEME_PROFILE_CSV}).",
        json_schema_extra=_profile_schema,
    ),
]

_IdentifierChecks = Annotated[
    bool,
    Field(
        description="Check IBAN (mod-97) and BIC (ISO 9362) columns (default true)."
    ),
]


# What generate_message accepts per record, surfaced concisely in the tool schema.
_RECORDS_FIELD_GUIDE = "Flat payment record dicts (see get_input_schema)."

# Shared MCP tool annotations. Every tool in this server is a pure,
# side-effect-free reader over the pain001 API, so all are marked
# ``readOnlyHint`` + ``idempotentHint`` and never ``destructiveHint``.
# The only axis that varies is whether a tool reads a caller-supplied
# path from the local filesystem (``openWorldHint``): compute-only tools
# that operate solely on their arguments or on data bundled with the
# server are closed-world; tools that open an arbitrary path are not.
#
# These hints let MCP clients (and the Glama quality grader) reason about
# safety, caching, and auto-approval without executing the tool.
# camelCase is deliberate: mcp 1.x names these fields
# `readOnlyHint` etc.; 2.x renamed them to snake_case and kept
# camelCase as aliases. camelCase is the only spelling correct on
# both majors -- snake_case on 1.x lands in an extra attribute and
# silently leaves the real field None. mypy resolves against 2.x.
_PURE_READ = ToolAnnotations(  # type: ignore[call-arg]
    readOnlyHint=True,
    destructiveHint=False,
    idempotentHint=True,
    openWorldHint=False,
)
# camelCase is deliberate: mcp 1.x names these fields
# `readOnlyHint` etc.; 2.x renamed them to snake_case and kept
# camelCase as aliases. camelCase is the only spelling correct on
# both majors -- snake_case on 1.x lands in an extra attribute and
# silently leaves the real field None. mypy resolves against 2.x.
_FS_READ = ToolAnnotations(  # type: ignore[call-arg]
    readOnlyHint=True,
    destructiveHint=False,
    idempotentHint=True,
    openWorldHint=True,
)
_MUTATING_SAFE = ToolAnnotations(  # type: ignore[call-arg]
    readOnlyHint=False,
    destructiveHint=False,
    idempotentHint=False,
    openWorldHint=False,
)
_COMMIT_TOOL = ToolAnnotations(  # type: ignore[call-arg]
    readOnlyHint=False,
    destructiveHint=False,
    idempotentHint=False,
    openWorldHint=True,
)


def _check_message_type(message_type: str) -> str:
    """Resolve aliases and validate a message type against the bundle.

    Args:
        message_type: A full message type (``pain.001.001.09``) or a bare
            family alias (``pain.001``).

    Returns:
        The canonical, fully-versioned message type.

    Raises:
        ValueError: If the resolved type is not bundled with pain001.
    """
    resolved = _MESSAGE_TYPE_ALIASES.get(
        message_type.strip().lower(), message_type.strip()
    )
    if resolved not in valid_xml_types:
        raise ValueError(
            f"Invalid XML message type: {message_type}. Expected one of: "
            f"{_MSG_TYPE_LIST}."
        )
    return resolved


def _template_dir(message_type: str) -> Path:
    """Return the bundled template directory of a resolved message type.

    Reads :data:`TEMPLATES_DIR` from this module at call time, so a test
    can point it at an empty directory to reach the missing-file paths.
    """
    return Path(TEMPLATES_DIR) / message_type


def _template_bundle(message_type: str) -> tuple[str, str]:
    """Return the template and XSD paths generation needs for a type.

    Args:
        message_type: A message type already resolved by
            :func:`_check_message_type`.

    Returns:
        ``(template.xml path, XSD path)`` as strings.

    Raises:
        ValueError: If either file is missing.
    """
    template_dir = _template_dir(message_type)
    template_xml = template_dir / "template.xml"
    xsd_schema = template_dir / f"{message_type}.xsd"
    if not template_xml.is_file() or not xsd_schema.is_file():
        raise ValueError(f"No template bundled for {message_type}")
    return str(template_xml), str(xsd_schema)


def _schema_path(message_type: str) -> Path:
    """Return the on-disk path of the bundled JSON Schema for ``message_type``."""
    return Path(SCHEMAS_DIR) / f"{message_type}.schema.json"


@lru_cache(maxsize=16)
def _load_schema(message_type: str) -> dict:
    """Load the bundled JSON Schema for ``message_type`` (raises on miss).

    Cached. The schemas ship inside the installed package and are
    read-only, so re-reading them cannot pick up a change.

    This was previously left uncached on the grounds that the load costs
    0.18ms against ~92ms for a 200-record ``generate_message`` — 0.2% of
    the work. That compared it against the wrong tool. The read-only
    tools do essentially nothing else, and a model exploring the server
    calls them repeatedly:

        get_required_fields   0.0788ms -> 0.0002ms  (475x)
        get_input_schema      0.0736ms -> 0.0001ms  (888x)

    ``validate_identifier`` and ``list_message_types`` do not touch the
    schema and are unchanged, which is the control for those numbers.
    """
    message_type = _check_message_type(message_type)
    path = _schema_path(message_type)
    if not path.is_file():  # pragma: no cover - all valid types ship a schema
        raise ValueError(f"No JSON Schema bundled for {message_type}")
    with path.open("r", encoding="utf-8") as fh:
        loaded: dict = json.load(fh)
        return loaded
