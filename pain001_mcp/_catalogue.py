# SPDX-FileCopyrightText: 2023-2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

"""Discovery tools: message types, schemas, required fields, templates, formats.

Also the ``pain001://schema/{message_type}`` resource and the
``build_payment_batch`` prompt, which point an agent at these tools.
"""

import csv
import io
from typing import Annotated, Literal, cast

from pain001.constants import valid_xml_types
from pain001.templates import DEFAULT_TEMPLATE_REGISTRY
from pydantic import Field

from pain001_mcp._common import (
    _check_message_type,
    _load_schema,
    _MessageType,
    _template_dir,
)
from pain001_mcp._shapes import SchemaResult

# Data formats the underlying ``pain001`` library can load. Surfaces what an
# agent can offer the user without poking the filesystem.
_SUPPORTED_FORMATS = [
    {"id": "csv", "name": "Comma-Separated Values", "extension": ".csv"},
    {"id": "sqlite", "name": "SQLite database", "extension": ".db"},
    {"id": "json", "name": "JSON array of records", "extension": ".json"},
    {
        "id": "jsonl",
        "name": "Newline-delimited JSON (one record per line)",
        "extension": ".jsonl",
    },
    {
        "id": "parquet",
        "name": "Apache Parquet (requires pain001[parquet] extra)",
        "extension": ".parquet",
    },
]

_SchemaSection = Annotated[
    Literal["schema", "required", "columns"],
    Field(
        description=(
            "Which view of the message type's input contract to return: "
            "'schema' (default) for the full JSON Schema with types and "
            "constraints, 'required' for only the mandatory field names, "
            "or 'columns' for the ordered CSV template column headers."
        )
    ),
]


def _display_name(message_type: str) -> str:
    """Return the core's ISO 20022 name for a type, else the type itself.

    The name is ``TemplateMetadata.display_name`` (pain001 >= 0.0.81),
    such as ``Customer Credit Transfer Initiation V09``, so this server
    never restates the names. A type the registry does not describe keeps
    its code rather than failing the whole listing.
    """
    try:
        return str(
            DEFAULT_TEMPLATE_REGISTRY.get_template(message_type).display_name
        )
    except KeyError:
        return message_type


def _template_columns(message_type: str) -> list[str]:
    """Read the bundled CSV header row for a canonical message type."""
    sample = _template_dir(message_type) / "template.csv"
    if not sample.is_file():
        raise ValueError(f"No bundled CSV template for {message_type}")
    reader = csv.reader(io.StringIO(sample.read_text(encoding="utf-8")))
    return list(next(reader, []))


def list_message_types() -> list[dict]:
    """List every supported ISO 20022 pain.001 and pain.008 message type code
    alongside its official human display name (for example 'pain.001.001.09' or
    'pain.008.001.08'). Call this first to discover valid message_type
    identifiers; pass a chosen type to get_input_schema for field contracts or
    call list_supported_formats for on-disk loader extensions. Pure in-memory
    lookup returning {"message_type", "name"} rows with no external I/O.

    Returns a list of ``{"message_type": ..., "name": ...}`` dictionaries,
    one per supported message type.
    """
    return [
        {"message_type": mt, "name": _display_name(mt)}
        for mt in valid_xml_types
    ]


def get_input_schema(
    message_type: _MessageType,
    section: _SchemaSection = "schema",
) -> SchemaResult:
    """Inspect the flat-record input contract for an ISO 20022 message_type
    (such as 'pain.001.001.09' or family alias 'pain.001'). Select
    section='schema' (default) for the full JSON Schema with types and
    patterns, section='required' for mandatory field names only, or
    section='columns' for ordered CSV template headers. Call list_message_types
    to discover types, or pass assembled rows to validate_records; unsupported
    types or sections return {"error": ...} without raising.

    Args:
        message_type: A supported ISO 20022 pain message type.
        section: ``'schema'`` (default), ``'required'`` or ``'columns'``.

    Returns:
        A ``SchemaResult`` object for the requested section, or
        ``{"error": ...}`` when the message type, template or section is
        unsupported.
    """
    try:
        if section == "schema":
            return cast(SchemaResult, _load_schema(message_type))
        canonical = _check_message_type(message_type)
        if section == "required":
            required = _load_schema(canonical).get("required", [])
            return {"message_type": canonical, "required": list(required)}
        if section == "columns":
            return {
                "message_type": canonical,
                "columns": _template_columns(canonical),
            }
        raise ValueError(
            f"Unsupported schema section: {section!r} "
            "(expected 'schema', 'required' or 'columns')"
        )
    except ValueError as exc:
        return {"error": str(exc)}


def list_supported_formats() -> list[dict]:
    """List every on-disk payment data format and file extension (.csv, .db,
    .json, .jsonl, .parquet) accepted by generate_message_from_file. Use this
    to check which local file types the loader reads (noting Parquet requires
    the pain001[parquet] extra); for ISO 20022 XML message editions, call
    list_message_types. Pure in-memory lookup returning {"id", "name",
    "extension"} entries with no filesystem access.

    Returns a list of ``{"id", "name", "extension"}`` dictionaries.
    """
    return [dict(fmt) for fmt in _SUPPORTED_FORMATS]


def schema_resource(message_type: _MessageType) -> str:
    """Expose the official XSD schema text for a message type as a resource.

    MCP clients can subscribe to or fetch ``pain001://schema/{type}`` to
    pull the canonical XSD without having to install pain001 themselves.

    Args:
        message_type: A supported ISO 20022 pain message type.

    Returns:
        The XSD schema text. Raises ``ValueError`` for an unsupported type.
    """
    message_type = _check_message_type(message_type)
    xsd = _template_dir(message_type) / f"{message_type}.xsd"
    return xsd.read_text(encoding="utf-8")


def build_payment_batch(
    message_type: _MessageType = "pain.001.001.09",
) -> str:
    """Guided prompt for assembling a compliant payment batch.

    The MCP client sends this to the model to teach it the recommended
    tool order: discover columns, build rows, validate, then generate.

    Args:
        message_type: The target ISO 20022 pain message type.

    Returns:
        A prompt string instructing the model how to proceed.
    """
    return (
        f"Help me build a compliant {message_type} batch. First call "
        f"get_input_schema('{message_type}', section='columns') for the "
        "column layout, then call "
        f"get_input_schema('{message_type}', section='required') and "
        f"get_input_schema('{message_type}') for the typed contract. "
        "Assemble one dict per payment, validate them with "
        "validate_records (and validate_payment_scheme for SEPA), "
        "then call generate_message to produce the XML."
    )
