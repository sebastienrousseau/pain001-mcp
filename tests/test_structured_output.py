# Copyright (C) 2023-2026 Sebastien Rousseau.
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Every tool's result validates against the outputSchema it declares.

The unit tests call the handler functions directly, which never runs the
SDK's structured-output validation. This calls each tool through the
server with real arguments, the way a client does, so a declared shape
that disagrees with what the tool returns fails here rather than at an
agent's first call.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
from pain001.corpus import get_file

pytest.importorskip("mcp")
compat = pytest.importorskip("pain001_mcp._mcp_compat")

import pain001_mcp.server as server  # noqa: E402

MT = "pain.001.001.09"
RECORD = {
    "id": "MSG-1",
    "date": "2026-09-18T09:00:00",
    "initiator_name": "Acme GmbH",
    "payment_information_id": "PMT-1",
    "payment_method": "TRF",
    "batch_booking": False,
    "requested_execution_date": "2026-09-19",
    "debtor_name": "Acme GmbH",
    "debtor_account_IBAN": "DE89370400440532013000",
    "debtor_agent_BIC": "COBADEFFXXX",
    "charge_bearer": "SLEV",
    "payment_id": "E2E-1",
    "payment_amount": 100.0,
    "currency": "EUR",
    "creditor_agent_BIC": "DEUTDEFFXXX",
    "creditor_name": "Beta AG",
    "creditor_account_IBAN": "DE02120300000000202051",
    "remittance_information": "Invoice 1",
}

_staged_for_clearing = server.stage_payment_batch(MT, [RECORD])
_staged_for_commit = server.stage_payment_batch(MT, [RECORD])

CALLS = {
    "list_message_types": {},
    "get_input_schema": {"message_type": MT},
    "validate_records": {"message_type": MT, "records": [RECORD]},
    "suggest_record_fix": {
        "record": RECORD,
        "validation_error": {"field": "payment_amount", "rule": "CHARSET"},
        "message_type": MT,
    },
    "validate_identifier": {"kind": "iban", "value": "DE89370400440532013000"},
    "generate_message": {"message_type": MT, "records": [RECORD]},
    "list_supported_formats": {},
    "generate_message_async": {"message_type": MT, "records": [RECORD]},
    "parse_camt053": {"xml_file_path": "tests/fixtures/camt053_sample.xml"},
    "parse_pain002": {"xml_file_path": "tests/fixtures/pain002_sample.xml"},
    "validate_payment_scheme": {"records": [RECORD]},
    "simulate_payment_batch": {
        "message_type": MT,
        "records": [RECORD],
        "scheme": "sepa-sct",
    },
    "migrate_records": {
        "from_version": "pain.001.001.03",
        "to_version": MT,
        "records": [RECORD],
    },
    "validate_xml_against_schema": {"xml_content": "<x/>", "message_type": MT},
    "sanitize_to_iso20022_charset": {"value": "Zürich"},
    "list_corpus_files": {},
    "get_corpus_file": {"scenario_id": "gb.fps.single", "version": MT},
    "project_face": {
        "xml_content": get_file("de.sepa.sct-salary", MT),
        "face": "berlin_group",
    },
    "check_payment_file": {
        "xml_content": get_file("de.sepa.sct-salary", MT),
        "scheme": "sepa-sct",
    },
    "stage_payment_batch": {"message_type": MT, "records": [RECORD]},
    "simulate_clearing": {
        "stage_id": _staged_for_clearing["stage_id"],
        "clearing_system": "EPC-SEPA",
    },
    "commit_payment_batch": {
        "stage_id": _staged_for_commit["stage_id"],
        "confirmation_token": _staged_for_commit["confirmation_token"],
    },
}


def _tools() -> list[str]:
    return [t.name for t in asyncio.run(server.server.list_tools())]


def test_tool_count_stays_within_coherence_ceiling() -> None:
    """MCP-SERVER-STANDARD.md section 4 caps each server at 25 tools."""
    assert len(_tools()) == 24


def test_every_tool_declares_an_output_schema() -> None:
    """An agent reads the shape before it calls; every tool must publish one."""
    missing = [
        t.name
        for t in asyncio.run(server.server.list_tools())
        if not (
            getattr(t, "outputSchema", None)
            or getattr(t, "output_schema", None)
        )
    ]
    assert missing == []


def test_the_call_table_covers_every_tool_that_runs_in_process() -> None:
    """Tools this table skips are the ones that read a CSV path or convert MT101."""
    skipped = set(_tools()) - set(CALLS)
    assert skipped == {"generate_message_from_file", "convert_mt101"}


@pytest.mark.parametrize("name", sorted(CALLS))
def test_tool_result_validates_against_its_schema(name: str) -> None:
    """A real call through the server succeeds and carries structured content."""
    result = asyncio.run(server.server.call_tool(name, CALLS[name]))
    text = compat.result_content(result)[0].text[:300]
    assert not compat.result_is_error(result), text
    assert compat.result_structured(result) is not None


@pytest.mark.parametrize(
    ("name", "args"),
    [
        ("get_input_schema", {"message_type": MT, "section": "required"}),
        ("get_input_schema", {"message_type": MT, "section": "columns"}),
        ("validate_payment_scheme", {}),
        (
            "list_corpus_files",
            {"version": MT, "include_coverage": True},
        ),
        (
            "get_corpus_file",
            {
                "scenario_id": "gb.fps.single",
                "version": MT,
                "detail": "provenance",
            },
        ),
        (
            "get_corpus_file",
            {"scenario_id": "gb.fps.single", "version": MT, "detail": "both"},
        ),
        ("project_face", {}),
    ],
)
def test_consolidated_parameter_modes_validate_against_schema(
    name: str, args: dict
) -> None:
    """Every parameterised discovery/detail mode validates its outputSchema."""
    result = asyncio.run(server.server.call_tool(name, args))
    text = compat.result_content(result)[0].text[:300]
    assert not compat.result_is_error(result), text
    assert compat.result_structured(result) is not None


@pytest.mark.parametrize(
    ("name", "args"),
    [
        ("get_corpus_file", {"scenario_id": "zz.none", "version": MT}),
        ("project_face", {"xml_content": "<x/>", "face": "iso_2018"}),
        ("check_payment_file", {"xml_content": "<x/>"}),
        ("validate_identifier", {"kind": "lei", "value": "x"}),
        (
            "get_input_schema",
            {"message_type": "pain.999.001.01", "section": "columns"},
        ),
        (
            "simulate_payment_batch",
            {"message_type": "pain.999.001.01", "records": [RECORD]},
        ),
        (
            "stage_payment_batch",
            {"message_type": "pain.999.001.01", "records": [RECORD]},
        ),
        (
            "simulate_clearing",
            {"stage_id": "stage_nonexistent", "clearing_system": "EPC-SEPA"},
        ),
        (
            "commit_payment_batch",
            {"stage_id": "stage_nonexistent", "confirmation_token": "tok_bad"},
        ),
    ],
)
def test_error_payloads_validate_too(name: str, args: dict) -> None:
    """The {"error": ...} answer is part of every declared shape."""
    result = asyncio.run(server.server.call_tool(name, args))
    assert not compat.result_is_error(result)
    payload = compat.result_structured(result)
    filled = {key for key, value in payload.items() if value is not None}
    assert filled == {"error"}


def test_parse_camt053_reports_every_statement(tmp_path) -> None:
    """A two-statement camt.053 keeps both statements in structured content."""
    sample = Path("tests/fixtures/camt053_sample.xml").read_text()
    start, end = sample.index("<Stmt>"), sample.index("</Stmt>") + 7
    statement = sample[start:end]
    second = statement.replace("<Id>", "<Id>SECOND-", 1)
    path = tmp_path / "two.xml"
    path.write_text(sample[:end] + second + sample[end:])
    result = asyncio.run(
        server.server.call_tool("parse_camt053", {"xml_file_path": str(path)})
    )
    structured = compat.result_structured(result)
    ids = [s["statement_id"] for s in structured["statements"]]
    assert len(ids) == 2
    assert ids[1].startswith("SECOND-")
