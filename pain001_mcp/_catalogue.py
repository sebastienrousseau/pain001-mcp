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
    """List every supported ISO 20022 pain message type and its human name.

    Use this first, before any generation or validation call, to discover
    the exact ``message_type`` strings this server accepts (for example
    ``'pain.001.001.09'`` or ``'pain.008.001.08'``). Returns message-type
    codes and display names only; pass a ``message_type`` to
    ``get_input_schema`` to inspect its schema, required fields or CSV
    columns, or call ``list_supported_formats`` for file-loader formats.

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
    """Inspect a message type's input contract: JSON Schema, required fields, or CSV columns.

    Use this to learn a message type's flat-record contract before building
    rows (e.g. ``message_type='pain.001.001.09'``):

    * ``section='schema'`` (default): full JSON Schema (properties, types,
      patterns, required list).
    * ``section='required'``: ``{"message_type", "required"}`` listing only
      the mandatory field names.
    * ``section='columns'``: ``{"message_type", "columns"}`` listing the
      ordered header columns from the bundled ``template.csv`` sample.

    To check actual records against this contract, call ``validate_records``.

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
    """List the on-disk data formats the pain001 loader can read.

    Use this to tell a user which file extensions they may supply to
    ``generate_message_from_file`` (e.g. ``.csv``, ``.db``, ``.json``).
    This lists data-source formats; for ISO 20022 message types call
    ``list_message_types``.

    Returns a list of ``{"id", "name", "extension"}`` dictionaries
    covering CSV, SQLite, JSON, JSONL, and Parquet (the last requires the
    ``pain001[parquet]`` extra).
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
