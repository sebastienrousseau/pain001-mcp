# SPDX-FileCopyrightText: 2023-2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

"""Bank-reply tools: camt.053 statements and pain.002 status reports.

Both read a file the caller names, through the core parsers and their
path guards, and return the parsed content or an ``{"error": ...}``
payload.
"""

from typing import Annotated, cast

from pain001 import parse_camt053_statement, parse_pain002_report
from pydantic import Field

from pain001_mcp._shapes import Camt053Result, Pain002Result


def parse_camt053(
    xml_file_path: Annotated[
        str,
        Field(
            description=(
                "Local filesystem path to the camt.053 bank-statement XML "
                "file to parse."
            )
        ),
    ],
    xsd_file_path: Annotated[
        str | None,
        Field(
            description=(
                "Optional local path to a camt.053 XSD; when given, the "
                "document is validated against it before parsing. Omit to "
                "skip schema validation."
            )
        ),
    ] = None,
) -> Camt053Result:
    """Parse a camt.053 bank-to-customer account statement XML file from local
    disk (xml_file_path) into structured statement headers, balances, and
    booked transaction entries. Optionally validates against a local camt.053
    XSD (xsd_file_path) first, enforces read-only path guards, and returns
    structured JSON (including multi-statement payloads under "statements") or
    {"error": ...} on missing files, malformed XML, or XSD mismatches. Choose
    this for settled bank statements; for per-payment acceptance or rejection
    acknowledgements choose parse_pain002, and for pain.001 or pain.008
    initiation XML checks see check_payment_file.

    Args:
        xml_file_path: Filesystem path to the camt.053 XML statement.
        xsd_file_path: Optional path to a camt.053 XSD for upfront
            validation.

    Returns:
        The first statement's header and entries, every statement under
        ``statements``, or an ``{"error": ...}`` payload on failure.
    """
    try:
        return cast(
            Camt053Result,
            parse_camt053_statement(xml_file_path, xsd_file_path),
        )
    except Exception as exc:  # noqa: BLE001 - pain001 raises several types
        return {"error": str(exc)}


def parse_pain002(
    xml_file_path: Annotated[
        str,
        Field(
            description=(
                "Local filesystem path to the pain.002 payment-status report "
                "XML file to parse."
            )
        ),
    ],
    xsd_file_path: Annotated[
        str | None,
        Field(
            description=(
                "Optional local path to a pain.002 XSD; when given, the "
                "document is validated against it before parsing. Omit to "
                "skip schema validation."
            )
        ),
    ] = None,
) -> Pain002Result:
    """Parse a pain.002 customer payment status report XML file from local disk
    (xml_file_path) into structured group-header statuses, per-transaction
    acceptance or rejection codes, and status reasons. Optionally validates
    against a local pain.002 XSD (xsd_file_path) first, reads strictly through
    path-guarded local I/O, and returns structured JSON or {"error": ...} on
    missing paths, invalid XML, or schema violations without raising
    exceptions. Choose this for bank submission acknowledgements; for settled
    account statements choose parse_camt053, and for pain.001 or pain.008 XML
    validation choose check_payment_file or validate_xml_against_schema.

    Args:
        xml_file_path: Filesystem path to the pain.002 XML report.
        xsd_file_path: Optional path to a pain.002 XSD for upfront
            validation.

    Returns:
        A dict with the group header and transaction statuses, or an
        ``{"error": ...}`` payload on failure.
    """
    try:
        return cast(
            Pain002Result, parse_pain002_report(xml_file_path, xsd_file_path)
        )
    except Exception as exc:  # noqa: BLE001 - pain001 raises several types
        return {"error": str(exc)}
