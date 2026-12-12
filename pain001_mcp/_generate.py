# SPDX-FileCopyrightText: 2023-2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

"""Generation tools: pain XML from records in memory or from a data file.

The rows climb the core's validation ladder first, as ``pain001
generate`` and the REST API's generate route make them, so nothing is
generated that those refuse; the XML is then XSD-validated by the core
before it is returned. No tool here writes a file.
``validate_xml_against_schema`` runs the same XSD check on an XML string
the caller already holds.
"""

import asyncio
from typing import Annotated, Any

from pain001 import generate_xml_string
from pain001.async_adapter import generate_xml_string_async
from pain001.exceptions import Pain001Error
from pain001.validation.ladder import load_valid
from pain001.xml.validate_via_xsd import validate_xml_string_via_xsd
from pydantic import Field

from pain001_mcp._common import (
    _RECORDS_FIELD_GUIDE,
    _check_message_type,
    _IdentifierChecks,
    _MessageType,
    _template_bundle,
    _template_dir,
)
from pain001_mcp._ladder import error_payload, prepared
from pain001_mcp._shapes import XsdResult


def _admit(
    message_type: str, source: str | list[dict[str, Any]], checks: bool
) -> tuple[str, str, str, list[dict[str, Any]]]:
    """Resolve the type and return its bundle and the admitted rows.

    Args:
        message_type: The type as the caller gave it (aliases allowed).
        source: A data file path, or records already ``prepared``.
        checks: If false, skip the IBAN, BIC and LEI checks.

    Returns:
        ``(message type, template path, XSD path, rows)``.

    A ``ValueError`` for an unknown type and the ladder's
    ``PaymentValidationError`` propagate.
    """
    message_type = _check_message_type(message_type)
    template_xml, xsd_schema = _template_bundle(message_type)
    rows = load_valid(source, message_type, checks)
    return message_type, template_xml, xsd_schema, rows


def generate_message(
    message_type: _MessageType,
    records: Annotated[
        list[dict],
        Field(description=_RECORDS_FIELD_GUIDE),
    ],
    identifier_checks: _IdentifierChecks = True,
) -> str:
    """Render an XSD-validated ISO 20022 pain.001 or pain.008 XML string
    synchronously from in-memory flat payment dicts for message_type (such as
    'pain.001.001.09' or alias 'pain.001'). Normalizes ergonomic aliases
    ('amount'/'currency', bare 'YYYY-MM-DD' dates, boolean batch_booking),
    computes transaction counts and control sums, runs full row and IBAN/BIC
    validation (unless identifier_checks=False), and verifies the output
    against the official XSD without writing to disk; on any fault, returns a
    JSON string {"error": ..., "issues": [...]} listing all findings at once.
    Choose this for interactive in-memory batches; prefer
    generate_message_async for large batches off the event loop,
    generate_message_from_file for local data files, or stage_payment_batch for
    dual-control file commits.

    Args:
        message_type: A supported ISO 20022 pain message type.
        records: One or more flat payment records.
        identifier_checks: If false, skip the IBAN and BIC checks.
    """
    try:
        message_type, template_xml, xsd_schema, rows = _admit(
            message_type, prepared(records), identifier_checks
        )
        return generate_xml_string(
            rows, message_type, template_xml, xsd_schema
        )
    except (ValueError, RuntimeError, Pain001Error) as exc:
        return error_payload(exc)


async def generate_message_async(
    message_type: _MessageType,
    records: Annotated[
        list[dict],
        Field(
            description=(
                "Same record shape and ergonomics as generate_message; use "
                "this async variant only when the batch is large. "
                + _RECORDS_FIELD_GUIDE
            )
        ),
    ],
    identifier_checks: _IdentifierChecks = True,
) -> str:
    """Render an XSD-validated ISO 20022 pain.001 or pain.008 XML string in a
    background worker thread so large in-memory record batches do not block
    concurrent requests on the asyncio event loop. Accepts the same record
    aliases, message_type values, and identifier_checks flag as
    generate_message, validates every row and the emitted XML against the
    official XSD without writing files, and returns either the XML string or a
    JSON {"error": ..., "issues": [...]} payload listing all findings. Choose
    generate_message for small interactive batches, or
    generate_message_from_file when rows live on disk.

    Args:
        message_type: A supported ISO 20022 pain message type.
        records: One or more flat payment records.
        identifier_checks: If false, skip the IBAN and BIC checks.
    """
    try:
        message_type, template_xml, xsd_schema, rows = await asyncio.to_thread(
            _admit, message_type, prepared(records), identifier_checks
        )
        return await generate_xml_string_async(
            rows, message_type, template_xml, xsd_schema
        )
    except (ValueError, RuntimeError, Pain001Error) as exc:
        return error_payload(exc)


def generate_message_from_file(
    message_type: _MessageType,
    data_file_path: Annotated[
        str,
        Field(
            description=(
                "Local filesystem path, below the server's working "
                "directory, to a payment data file: CSV (one record per "
                "row, a header matching the template columns, see "
                "get_input_schema with section='columns'), SQLite, JSON, "
                "JSONL or Parquet (see list_supported_formats)."
            )
        ),
    ],
) -> str:
    """Generate an XSD-validated ISO 20022 pain XML string from a payment data
    file on disk (.csv, .db, .json, .jsonl, or .parquet; see
    list_supported_formats) confined under the working directory for
    message_type. Enforces path-confinement, row-contract, IBAN/BIC, JSON
    Schema, and XSD checks without writing output files, reporting CSV or
    source line numbers inside a JSON {"error": ..., "issues": [...]} string on
    failure. Choose this when payment rows reside on disk; for in-memory dicts,
    prefer generate_message or generate_message_async.

    Args:
        message_type: A supported ISO 20022 pain message type.
        data_file_path: Path to the payment data file.

    Returns:
        The validated XML, or a JSON-encoded ``{"error", "issues"?}``
        payload as ``generate_message`` returns it.
    """
    try:
        message_type, template_xml, xsd_schema, rows = _admit(
            message_type, data_file_path, True
        )
        return generate_xml_string(
            rows, message_type, template_xml, xsd_schema
        )
    except Exception as exc:  # noqa: BLE001 - many concrete types possible
        return error_payload(exc)


def validate_xml_against_schema(
    xml_content: Annotated[
        str,
        Field(
            description=(
                "The full pain.001 / pain.008 XML document as a string, "
                "validated against the message type's official XSD."
            )
        ),
    ],
    message_type: _MessageType,
) -> XsdResult:
    """Validate an in-memory pain.001 or pain.008 XML string strictly against
    the bundled official ISO 20022 XSD for the specified message_type (such as
    'pain.001.001.09'). Pure closed-world XSD structural check with no
    filesystem I/O, returning {"valid": bool, "message_type": str} plus an
    "error" diagnostic when valid is False or message_type is unknown. Choose
    check_payment_file when you also need cross-element business rules, scheme
    profiles, or automatic namespace detection; for pre-XML flat records, see
    validate_records.

    Args:
        xml_content: The XML document as a string.
        message_type: A supported ISO 20022 pain message type.

    Returns:
        ``{"valid": bool, "message_type": str, "error": str?}`` -
        ``error`` is present only when ``valid`` is ``False``.
    """
    try:
        message_type = _check_message_type(message_type)
        xsd = _template_dir(message_type) / f"{message_type}.xsd"
        if not xsd.is_file():  # pragma: no cover - all valid types ship XSD
            return {"error": f"No XSD bundled for {message_type}"}
        try:
            ok = validate_xml_string_via_xsd(xml_content, str(xsd))
        except (
            Exception
        ) as exc:  # pragma: no cover - underlying API returns False, not raises
            return {
                "valid": False,
                "message_type": message_type,
                "error": str(exc),
            }
        return {"valid": bool(ok), "message_type": message_type}
    except ValueError as exc:
        return {"error": str(exc)}
