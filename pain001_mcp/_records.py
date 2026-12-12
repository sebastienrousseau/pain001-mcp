# SPDX-FileCopyrightText: 2023-2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

"""Record tools: schema checks, identifiers, fixes, migration, charset, MT101.

Each tool works on the records or text it is given; none reads or
writes a file.
"""

import unicodedata
from typing import Annotated, Any, Literal

from pain001 import sanitize_to_charset
from pain001.migration import VersionMapper
from pain001.validation import validate_bic, validate_iban
from pain001.validation.charset import ISO20022_ALLOWED_CHARACTERS
from pain001_loader_mt101.loader import parse_mt101
from pydantic import Field

from pain001_mcp._common import (
    _check_message_type,
    _IdentifierChecks,
    _MessageType,
)
from pain001_mcp._ladder import verdict
from pain001_mcp._shapes import (
    MigrateResult,
    SanitiseResult,
    ValidateIdentifierResult,
    ValidateRecordsResult,
)

# SWIFT extended ("Z") character set. The pain001 library only implements the
# SWIFT basic ("X") set (``ISO20022_ALLOWED_CHARACTERS``). The Z set is a strict
# superset that additionally permits the following 13 punctuation characters,
# per the SWIFT Standards MT General Information character-set definitions:
#
#     = ! " % & * < > ; { @ # _
#
# (Note: the Z set does NOT include the vertical bar ``|`` or the closing brace
# ``}`` — a ``}`` in a Z-charset field raises SWIFT error M60.) Deriving the Z
# set from the library's X set keeps the two in lockstep if pain001 ever revises
# its base table.
_SWIFT_Z_EXTRA_CHARACTERS: frozenset[str] = frozenset('=!"%&*<>;{@#_')
_SWIFT_Z_ALLOWED_CHARACTERS: frozenset[str] = (
    ISO20022_ALLOWED_CHARACTERS | _SWIFT_Z_EXTRA_CHARACTERS
)


def _sanitize_to_swift_z(value: str, replacement: str = " ") -> str:
    """Transliterate ``value`` into the SWIFT extended ("Z") character set.

    Mirrors :func:`pain001.sanitize_to_charset` (NFKD-decompose, drop combining
    marks, then replace anything outside the permitted set) but validates
    against the wider SWIFT Z set rather than the basic X set, so extended
    punctuation such as ``@``, ``&`` and ``_`` survives.

    Args:
        value: The text to transliterate.
        replacement: The string substituted for characters that are outside
            the Z set even after transliteration (default: a single space).

    Returns:
        A string containing only SWIFT Z permitted characters.
    """
    decomposed = unicodedata.normalize("NFKD", value)
    stripped = "".join(
        ch for ch in decomposed if not unicodedata.combining(ch)
    )
    return "".join(
        ch if ch in _SWIFT_Z_ALLOWED_CHARACTERS else replacement
        for ch in stripped
    )


_RecordsToValidate = Annotated[
    list[dict],
    Field(
        description=(
            "One or more flat payment records to validate, each a dict "
            "of field name -> value (see get_input_schema for the fields, "
            "or pass section='required' for the mandatory ones)."
        )
    ),
]


def validate_records(
    message_type: _MessageType,
    records: _RecordsToValidate,
    identifier_checks: _IdentifierChecks = True,
) -> ValidateRecordsResult:
    """Validate in-memory flat payment dictionaries against an ISO 20022
    message_type ('pain.001.001.09', 'pain.008.001.08', or alias 'pain.001')
    for required fields, amounts, dates, single-batch consistency, JSON Schema
    rules, and IBAN/BIC checksums (set identifier_checks=False to skip IBAN/BIC
    checks). Runs on copies without mutating caller dicts, rejects batch-level
    contract or identifier faults upfront (valid_count=0), otherwise checks
    every row in one pass and returns {"valid", "total", "valid_count",
    "errors"} with row, line, path, and P001-E... codes (or {"error": ...} for
    empty batches or unknown types). Prefer this for pre-generation row checks;
    see validate_payment_scheme for rail rulebooks, check_payment_file for
    existing XML documents, or validate_identifier for one IBAN/BIC.

    Args:
        message_type: A supported ISO 20022 pain message type.
        records: One or more flat payment records to validate.
        identifier_checks: If false, skip the IBAN and BIC checks.
    """
    try:
        message_type = _check_message_type(message_type)
    except ValueError as exc:
        return {"error": str(exc)}
    return verdict(message_type, records, identifier_checks)


def suggest_record_fix(
    record: Annotated[
        dict[str, Any],
        Field(description="One flat payment record; never modified."),
    ],
    validation_error: Annotated[
        dict[str, Any],
        Field(description="Finding with field (or path) and rule keys."),
    ],
    message_type: _MessageType = "pain.001.001.03",
) -> dict[str, Any]:
    """Suggest deterministic, review-only patches for non-financial fields on a
    single flat payment record given one validation_error dict (carrying
    field/path and rule/code keys from validate_records) and a message_type
    schema. Never alters input dicts and strictly refuses autofixes on
    financial or routing fields (IBANs, BICs, account numbers, amounts,
    currencies), returning candidate patches, a cannot_autofix reason, or
    {"error": ...}. Apply accepted patches yourself and re-verify with
    validate_records or sanitize_to_iso20022_charset.

    Args:
        record: A flat payment record, left unchanged.
        validation_error: Finding with field (or path) and rule keys.
        message_type: Supported schema supplying trusted field bounds.
    """
    try:
        from pain001.validation.corrections import (
            suggest_record_fix as suggest,
        )
    except ImportError:
        return {
            "error": "This tool requires the matching core feature build with record corrections."
        }
    try:
        return suggest(
            record, validation_error, _check_message_type(message_type)
        )
    except ValueError as exc:
        return {"error": str(exc)}


def validate_identifier(
    kind: Annotated[
        str,
        Field(
            description=(
                "Which identifier to validate: 'iban' or 'bic' "
                "(case-insensitive). Any other value returns an error."
            )
        ),
    ],
    value: Annotated[
        str,
        Field(
            description=(
                "The identifier string to check — an IBAN or BIC/SWIFT code "
                "matching the chosen kind."
            )
        ),
    ],
) -> ValidateIdentifierResult:
    """Validate a single financial routing identifier string by running ISO
    13616 mod-97 country-length checks when kind='iban' or ISO 9362
    8/11-character structural checks when kind='bic' (case-insensitive). Pure
    in-memory check returning {"kind", "value", "valid"} plus a diagnostic
    "error" reason when invalid or kind is unsupported. Choose this for
    standalone IBAN/BIC verification; for whole payment batches,
    validate_records and validate_payment_scheme check all embedded identifiers
    in one call.

    Args:
        kind: One of ``"iban"`` or ``"bic"`` (case-insensitive).
        value: The identifier value to check.
    """
    try:
        kind_norm = kind.lower()
        if kind_norm == "iban":
            ok, err = validate_iban(value, strict=False)
        elif kind_norm == "bic":
            ok, err = validate_bic(value, strict=False)
        else:
            raise ValueError(
                f"Unsupported identifier kind: {kind!r} "
                f"(expected 'iban' or 'bic')"
            )
        payload: ValidateIdentifierResult = {
            "kind": kind_norm,
            "value": value,
            "valid": bool(ok),
        }
        if not ok and err:
            payload["error"] = err
        return payload
    except ValueError as exc:
        return {"error": str(exc)}


_RecordsToMigrate = Annotated[
    list[dict],
    Field(
        description=(
            "Flat payment records in the from_version shape, each a dict "
            "of field name → value, to transform to to_version."
        )
    ),
]
_FromVersion = Annotated[
    str,
    Field(
        description=(
            "Source pain.001 schema version the records currently use, "
            "e.g. 'pain.001.001.03' — see list_message_types."
        )
    ),
]
_ToVersion = Annotated[
    str,
    Field(
        description=(
            "Target pain.001 schema version to migrate the records to, "
            "e.g. 'pain.001.001.09' — see list_message_types."
        )
    ),
]


def migrate_records(
    records: _RecordsToMigrate,
    from_version: _FromVersion,
    to_version: _ToVersion,
) -> MigrateResult:
    """Transform in-memory flat payment record dicts from one pain.001 edition
    (from_version, e.g. 'pain.001.001.03') to another (to_version, e.g.
    'pain.001.001.09'), mapping renamed elements and synthesising or dropping
    edition-specific fields on copies. Pure in-memory conversion returning
    {"records", "migrated", "from", "to"}, or {"error": ...} when an edition is
    unsupported. Verify migrated rows with validate_records and render XML with
    generate_message; to convert legacy SWIFT MT101 text, see convert_mt101.

    Args:
        records: Records in the ``from_version`` shape.
        from_version: Source pain.001 version (e.g. ``"pain.001.001.03"``).
        to_version: Target pain.001 version (e.g. ``"pain.001.001.09"``).

    Returns:
        ``{"records": [...], "migrated": int, "from": str, "to": str}``
        or ``{"error": ...}``.
    """
    try:
        mapper = VersionMapper()
        migrated = mapper.migrate_rows(records, from_version, to_version)
        return {
            "records": migrated,
            "migrated": len(migrated),
            "from": from_version,
            "to": to_version,
        }
    except Exception as exc:  # noqa: BLE001 - DataSourceError + others
        return {"error": str(exc)}


_FreeText = Annotated[
    str,
    Field(
        description=(
            "A single free-text field value (e.g. a name or remittance "
            "line) to transliterate to the ISO 20022 Latin character set."
        )
    ),
]
_Charset = Annotated[
    Literal["SWIFT_X", "SWIFT_Z"],
    Field(
        description=(
            "Which SWIFT character set to sanitise against. 'SWIFT_X' "
            "(default) is the basic set permitted in most ISO 20022 / "
            "pain.001 fields: letters, digits, space and the punctuation "
            "/ - ? : ( ) . , ' + . 'SWIFT_Z' is the extended superset that "
            'additionally allows = ! " % & * < > ; { @ # _ (used in '
            "narrative / envelope fields); it does NOT allow | or }. Pick "
            "SWIFT_Z only when the target field is documented as Z-set."
        )
    ),
]


def sanitize_to_iso20022_charset(
    value: _FreeText,
    charset: _Charset = "SWIFT_X",
) -> SanitiseResult:
    """Transliterate a single free-text string (such as a party name or
    remittance line) into an ISO 20022 or SWIFT Latin character set by
    NFKD-decomposing accents (for example e-acute to e) and replacing remaining
    disallowed characters with spaces. Pick charset='SWIFT_X' (default basic
    letters, digits, space, and standard punctuation) or charset='SWIFT_Z'
    (extended narrative punctuation adding symbols like @, &, and #, while
    still excluding vertical bars and closing braces). Pure in-memory operation
    returning {"value", "sanitised", "was_valid", "changed"} for caller review;
    for full-batch charset compliance, see validate_payment_scheme or
    suggest_record_fix.

    Args:
        value: The text to sanitise.
        charset: ``"SWIFT_X"`` (default) or ``"SWIFT_Z"``.

    Returns:
        ``{"value": str, "sanitised": str, "was_valid": bool, "changed": bool}``.
    """
    if charset == "SWIFT_Z":
        cleaned = _sanitize_to_swift_z(value)
    else:
        cleaned = sanitize_to_charset(value)
    return {
        "value": value,
        "sanitised": cleaned,
        "was_valid": cleaned == value,
        "changed": cleaned != value,
    }


def convert_mt101(
    mt101_text: Annotated[
        str,
        Field(
            description=(
                "A legacy SWIFT MT101 (Request for Transfer) message as text "
                "— a bare ':tag:' field list or a raw '{4:...-}' block-4 "
                "envelope. An MT101 may carry several sequence-B transfers; "
                "each becomes its own record."
            )
        ),
    ],
) -> list[dict] | dict:
    """Parse a legacy SWIFT MT101 Request for Transfer text payload (either a
    bare ':tag:' field block or a '{4:...-}' envelope with one or more
    Sequence-B transfers) into flat pain.001 record dicts. Applies Sequence-A
    header defaults across each Sequence-B transaction in memory without
    touching the filesystem, returning one dict per transfer or {"error": ...}
    if mandatory tags (:20:, :30:, :21:, :32B:, beneficiary) are missing. Pass
    the resulting records to validate_records and generate_message; for
    pain.001 edition upgrades, see migrate_records.

    Args:
        mt101_text: The MT101 payload as a string.

    Returns:
        A list of flat pain.001 records (one per transaction), or an
        ``{"error": ...}`` dict if the MT101 is missing a mandatory field
        (``:20:``, ``:30:``, or per transaction ``:21:`` / ``:32B:`` /
        a named beneficiary) or is otherwise malformed.
    """
    try:
        return parse_mt101(mt101_text)
    except ValueError as exc:
        return {"error": str(exc)}
