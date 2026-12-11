# SPDX-FileCopyrightText: 2023-2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

"""Tests for the pain001 MCP server."""

import asyncio
import json
from pathlib import Path

import pytest

pytest.importorskip("mcp")

import pain001_mcp.server as server  # noqa: E402
from pain001_mcp import _common  # noqa: E402
from pain001_mcp._mcp_compat import (
    MCPServer,  # noqa: E402
    result_content,
    result_structured,
)

EXPECTED_TOOLS = {
    "list_message_types",
    "get_input_schema",
    "validate_records",
    "suggest_record_fix",
    "validate_identifier",
    "generate_message",
    "generate_message_async",
    "generate_message_from_file",
    "list_supported_formats",
    "parse_camt053",
    "parse_pain002",
    "validate_payment_scheme",
    "simulate_payment_batch",
    "migrate_records",
    "validate_xml_against_schema",
    "sanitize_to_iso20022_charset",
    "convert_mt101",
    "list_corpus_files",
    "get_corpus_file",
    "project_face",
    "stage_payment_batch",
    "simulate_clearing",
    "commit_payment_batch",
    "check_payment_file",
}


def _registered_tool_names() -> set[str]:
    """Return the names of every tool registered on the MCPServer server.

    Prefers the synchronous ``_tool_manager.list_tools()`` introspection;
    falls back to the async ``list_tools()`` API if unavailable.
    """
    manager = getattr(server.server, "_tool_manager", None)
    if manager is not None and hasattr(manager, "list_tools"):
        return {tool.name for tool in manager.list_tools()}
    tools = asyncio.run(server.server.list_tools())
    return {tool.name for tool in tools}


# ---------------------------------------------------------------------------
# Server module wiring
# ---------------------------------------------------------------------------
def test_server_and_main_are_well_formed():
    """The module exposes a MCPServer server and a callable ``main``."""
    assert isinstance(server.server, MCPServer)
    assert callable(server.main)


def test_all_tools_registered():
    """All nine tools are registered on the server."""
    assert _registered_tool_names() == EXPECTED_TOOLS


# ---------------------------------------------------------------------------
# Message-type discovery tools
# ---------------------------------------------------------------------------
def test_list_message_types_returns_supported_versions():
    """The list tool reports every supported message type."""
    result = server.list_message_types()
    assert isinstance(result, list)
    assert len(result) >= 9
    assert all("message_type" in row and "name" in row for row in result)
    assert any(row["message_type"] == "pain.001.001.09" for row in result)
    assert any(row["message_type"].startswith("pain.008") for row in result)


def test_get_input_schema_required_section_returns_known_field():
    """Required fields for pain.001.001.09 include known mandatory keys."""
    out = server.get_input_schema("pain.001.001.09", section="required")
    assert out["message_type"] == "pain.001.001.09"
    assert "id" in out["required"]
    assert "debtor_name" in out["required"]


def test_get_input_schema_unsupported_section_returns_error():
    """An unsupported section value returns a structured error payload."""
    out = server.get_input_schema("pain.001.001.09", section="unknown")  # type: ignore[arg-type]
    assert "error" in out
    assert "Unsupported schema section" in out["error"]


def test_get_input_schema_returns_properties():
    """The full schema includes a ``properties`` map."""
    schema = server.get_input_schema("pain.001.001.09")
    assert "properties" in schema
    assert "debtor_account_IBAN" in schema["properties"]


# ---------------------------------------------------------------------------
# Identifier validation
# ---------------------------------------------------------------------------
def test_validate_identifier_valid_and_invalid():
    """A known-good and known-bad IBAN are classified correctly."""
    good = server.validate_identifier("iban", "DE89370400440532013000")
    assert good["valid"] is True
    assert good["kind"] == "iban"
    assert "error" not in good

    bad = server.validate_identifier("iban", "NOTANIBAN")
    assert bad["valid"] is False
    assert "error" in bad


def test_validate_identifier_bic_round_trip():
    """A valid BIC succeeds, a malformed one fails with an error message."""
    good = server.validate_identifier("bic", "DEUTDEFFXXX")
    assert good["valid"] is True

    bad = server.validate_identifier("bic", "TOOSHORT")
    assert bad["valid"] is False
    assert "error" in bad


def test_validate_identifier_unsupported_kind_returns_error():
    """An unsupported identifier kind yields an error dict, not an exception."""
    result = server.validate_identifier("lei", "5493001KJTIIGC8Y1R12")
    assert "error" in result


# ---------------------------------------------------------------------------
# Record validation
# ---------------------------------------------------------------------------
def test_validate_records_reports_missing_required_fields():
    """Empty records report each missing required field."""
    report = server.validate_records("pain.001.001.09", [{}])
    assert report["valid"] is False
    assert report["valid_count"] == 0
    assert {err["code"] for err in report["errors"]} == {"P001-E010"}
    assert "creditor_name" in {err["path"] for err in report["errors"]}


def test_validate_records_accepts_valid_record(sample_record):
    """A complete record validates cleanly."""
    report = server.validate_records(
        "pain.001.001.09", [json_safe_record(sample_record)]
    )
    assert report["valid"] is True
    assert report["valid_count"] == report["total"]


def json_safe_record(record: dict) -> dict:
    """Return a copy of ``record`` with values coerced to schema types."""
    coerced = dict(record)
    coerced["nb_of_txs"] = int(coerced["nb_of_txs"])
    coerced["ctrl_sum"] = float(coerced["ctrl_sum"])
    coerced["payment_amount"] = float(coerced["payment_amount"])
    coerced["batch_booking"] = coerced["batch_booking"] == "true"
    coerced["date"] = "2026-01-15T10:30:00"
    return coerced


# ---------------------------------------------------------------------------
# XML generation
# ---------------------------------------------------------------------------
def test_generate_message_returns_xml(sample_record):
    """Generating pain.001.001.09 yields a validated XML document."""
    xml = server.generate_message("pain.001.001.09", [sample_record])
    assert isinstance(xml, str)
    assert xml.lstrip().startswith("<?xml")
    assert "Document" in xml


def test_invalid_message_type_returns_error_dict():
    """An unsupported message type returns an ``{"error": ...}`` dict."""
    req_result = server.get_input_schema("pain.999.999.99", section="required")
    schema_result = server.get_input_schema("pain.999.999.99")
    assert isinstance(schema_result, dict)
    assert "error" in schema_result
    assert "error" in req_result


def test_generate_message_error_is_serializable():
    """A failed generation returns a JSON-serializable error string."""
    out = server.generate_message("pain.999.999.99", [{}])
    payload = json.loads(out)
    assert "error" in payload


# ---------------------------------------------------------------------------
# Data-format discovery
# ---------------------------------------------------------------------------
def test_list_supported_formats_includes_csv_and_parquet():
    """The supported-formats tool reports the bundled data loaders."""
    formats = server.list_supported_formats()
    ids = {fmt["id"] for fmt in formats}
    assert {"csv", "sqlite", "json", "jsonl", "parquet"} <= ids
    assert all(
        {"id", "name", "extension"} <= set(fmt.keys()) for fmt in formats
    )


# ---------------------------------------------------------------------------
# Bank-reply parsers
# ---------------------------------------------------------------------------
def test_parse_camt053_invalid_path_returns_error(tmp_path):
    """A missing path returns an error payload, not an exception."""
    result = server.parse_camt053(str(tmp_path / "nope.xml"))
    assert "error" in result


def test_parse_pain002_invalid_path_returns_error(tmp_path):
    """A missing path returns an error payload, not an exception."""
    result = server.parse_pain002(str(tmp_path / "nope.xml"))
    assert "error" in result


def test_parse_camt053_parses_bundled_sample():
    """The bundled camt.053 sample parses to a header + entries structure."""
    sample = (
        Path(__file__).resolve().parents[1]
        / "tests"
        / "fixtures"
        / "camt053_sample.xml"
    )
    if not sample.is_file():
        pytest.skip("camt.053 sample fixture not present")
    parsed = server.parse_camt053(str(sample))
    assert "error" not in parsed
    assert isinstance(parsed, dict)


def test_parse_pain002_parses_bundled_sample():
    """The bundled pain.002 sample parses to a header + status structure."""
    sample = (
        Path(__file__).resolve().parents[1]
        / "tests"
        / "fixtures"
        / "pain002_sample.xml"
    )
    if not sample.is_file():
        pytest.skip("pain.002 sample fixture not present")
    parsed = server.parse_pain002(str(sample))
    assert "error" not in parsed
    assert isinstance(parsed, dict)


# ---------------------------------------------------------------------------
# MCPServer dispatch layer (end-to-end through the protocol surface)
# ---------------------------------------------------------------------------
def test_call_tool_through_fastmcp():
    """Tools are invocable through the MCPServer dispatch layer."""

    async def go():
        result = await server.server.call_tool(
            "validate_identifier",
            {"kind": "iban", "value": "DE89370400440532013000"},
        )
        # 2.x returns a CallToolResult (read .content); 1.x returned
        # the content list, or a (content, structured) tuple.
        content = result_content(result)
        block = content[0] if isinstance(content, list | tuple) else content
        text = getattr(block, "text", None)
        if text is None and isinstance(result, tuple):
            text = json.dumps(result[1])
        return json.loads(text)

    payload = asyncio.run(go())
    assert payload["valid"] is True


def test_call_tool_list_supported_formats_through_fastmcp():
    """``list_supported_formats`` dispatches through MCPServer and serializes."""

    async def go():
        result = await server.server.call_tool("list_supported_formats", {})
        # 2.x returns a CallToolResult (read .content); 1.x returned
        # the content list, or a (content, structured) tuple.
        # Prefer the structured payload: 2.x emits one content block per
        # item for a list return, where 1.x emitted a single JSON array,
        # so parsing block[0] gives different answers per major.
        structured = result_structured(result)
        if structured is not None:
            return structured
        content = result_content(result)
        block = content[0] if isinstance(content, list | tuple) else content
        return json.loads(block.text)

    payload = asyncio.run(go())
    # Newer MCPServer wraps list returns in ``{"result": [...]}`` when
    # serializing; older versions return the raw list. Accept both.
    items = payload["result"] if isinstance(payload, dict) else payload
    assert isinstance(items, list)
    assert any(fmt["id"] == "csv" for fmt in items)


# ---------------------------------------------------------------------------
# Coverage gates: rarely-hit defensive branches
# ---------------------------------------------------------------------------
# Note: pain001 >=0.0.51 ships JSON Schemas for every entry in
# ``valid_xml_types``, so the ``_load_schema`` "no schema bundled" branch
# and the ``validate_records`` error-payload branch it backs are defensive
# only. They are marked ``# pragma: no cover`` in ``pain001_mcp/_common.py``.


def test_generate_message_template_missing_returns_error(
    sample_record, monkeypatch, tmp_path
):
    """``generate_message`` reports an error when bundled templates vanish."""
    monkeypatch.setattr(_common, "TEMPLATES_DIR", tmp_path)
    out = server.generate_message("pain.001.001.09", [sample_record])
    payload = json.loads(out)
    assert "error" in payload
    assert "No template bundled" in payload["error"]


def test_generate_message_template_xml_missing(
    sample_record, monkeypatch, tmp_path
):
    """The "no template" branch fires when only the XSD half is missing."""
    md = tmp_path / "pain.001.001.09"
    md.mkdir()
    # Provide the XSD but not the template.xml so the ``or not is_file()``
    # right-hand operand is the trigger.
    (md / "pain.001.001.09.xsd").write_text("<schema/>")
    monkeypatch.setattr(_common, "TEMPLATES_DIR", tmp_path)
    out = server.generate_message("pain.001.001.09", [sample_record])
    assert "No template bundled" in json.loads(out)["error"]


def test_main_runs_the_fastmcp_server(monkeypatch):
    """``main()`` is a thin wrapper around ``server.run``."""
    calls: list[tuple] = []

    def fake_run(*args, **kwargs):
        calls.append((args, kwargs))

    monkeypatch.setattr(server.server, "run", fake_run)
    server.main([])
    assert calls == [((), {})]


# ---------------------------------------------------------------------------
# Async + file-driven tools
# ---------------------------------------------------------------------------
def test_generate_message_async_returns_xml(sample_record):
    """The async wrapper produces the same XML as ``generate_message``."""
    xml = asyncio.run(
        server.generate_message_async("pain.001.001.09", [sample_record])
    )
    assert xml.lstrip().startswith("<?xml")
    assert "Document" in xml


def test_generate_message_async_unknown_type_returns_error():
    """An unsupported message type yields a JSON-encoded error payload."""
    out = asyncio.run(server.generate_message_async("pain.999.999.99", [{}]))
    payload = json.loads(out)
    assert "error" in payload


def test_generate_message_async_template_missing_returns_error(
    sample_record, monkeypatch, tmp_path
):
    """``generate_message_async`` mirrors the template-missing defensive path."""
    monkeypatch.setattr(_common, "TEMPLATES_DIR", tmp_path)
    out = asyncio.run(
        server.generate_message_async("pain.001.001.09", [sample_record])
    )
    payload = json.loads(out)
    assert "No template bundled" in payload["error"]


def test_generate_message_from_file_round_trip(
    sample_record, tmp_path, monkeypatch
):
    """A CSV on disk renders to the same XML as in-memory records.

    ``pain001.security.validate_path`` constrains data files to the
    current working directory, so the test ``chdir``s into ``tmp_path``
    before writing the CSV.
    """
    monkeypatch.chdir(tmp_path)
    fields = list(sample_record.keys())
    csv_path = tmp_path / "payments.csv"
    csv_path.write_text(
        ",".join(fields)
        + "\n"
        + ",".join(str(sample_record[k]) for k in fields)
        + "\n"
    )
    xml = server.generate_message_from_file("pain.001.001.09", "payments.csv")
    assert xml.lstrip().startswith("<?xml")


def test_generate_message_from_file_missing_path_returns_error(tmp_path):
    """A missing CSV path returns a JSON-encoded error, not an exception."""
    out = server.generate_message_from_file(
        "pain.001.001.09", str(tmp_path / "nope.csv")
    )
    assert "error" in json.loads(out)


@pytest.mark.parametrize("path", ["/etc/hosts.csv", "../outside.csv"])
def test_generate_message_from_file_refuses_paths_outside_the_cwd(
    path, tmp_path, monkeypatch
):
    """The core loader's path guard applies: nothing outside the cwd."""
    work = tmp_path / "work"
    work.mkdir()
    (tmp_path / "outside.csv").write_text("id\n1\n", encoding="utf-8")
    monkeypatch.chdir(work)
    out = json.loads(
        server.generate_message_from_file("pain.001.001.09", path)
    )
    assert out["error"].startswith("Data file validation failed")
    assert "Path " in out["error"]


# ---------------------------------------------------------------------------
# Path-traversal regression on the bank-reply parsers
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "path",
    [
        "../../etc/passwd",
        "/etc/passwd",
        "/dev/null",
    ],
)
def test_parse_camt053_rejects_traversal_paths(path):
    """The MCP parser surface never opens caller-supplied escape paths."""
    result = server.parse_camt053(path)
    assert "error" in result


@pytest.mark.parametrize(
    "path",
    [
        "../../etc/passwd",
        "/etc/passwd",
        "/dev/null",
    ],
)
def test_parse_pain002_rejects_traversal_paths(path):
    """The MCP parser surface never opens caller-supplied escape paths."""
    result = server.parse_pain002(path)
    assert "error" in result


# ---------------------------------------------------------------------------
# Examples kept honest: import + execute so coverage catches drift
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Ported in-tree features (parity with pain001.mcp.server)
# ---------------------------------------------------------------------------
def test_get_input_schema_columns_returns_columns_for_known_type():
    """``get_input_schema(..., section='columns')`` lists bundled CSV columns."""
    result = server.get_input_schema("pain.001.001.09", section="columns")
    assert result["message_type"] == "pain.001.001.09"
    assert isinstance(result["columns"], list)
    assert "id" in result["columns"]
    assert "debtor_account_IBAN" in result["columns"]


def test_get_input_schema_columns_unknown_type_returns_error():
    """An unsupported type yields an ``{"error": ...}`` payload."""
    out = server.get_input_schema("pain.999.999.99", section="columns")
    assert "error" in out


def test_get_input_schema_columns_missing_file_returns_error(
    monkeypatch, tmp_path
):
    """Missing bundled CSV template surfaces a defensive error."""
    monkeypatch.setattr(_common, "TEMPLATES_DIR", tmp_path)
    out = server.get_input_schema("pain.001.001.09", section="columns")
    assert "No bundled CSV template" in out["error"]


def test_validate_payment_scheme_reports_violations_for_bad_rows():
    """A clearly invalid record set produces structured violations."""
    bad_rows = [{"id": "X", "payment_amount": "0", "currency": "EUR"}]
    out = server.validate_payment_scheme(bad_rows, "sepa-sct")
    assert out["profile"] == "sepa-sct"
    assert out["is_valid"] is False
    assert isinstance(out["violations"], list)
    assert out["violations"], "expected at least one violation"


def test_validate_payment_scheme_unknown_profile_returns_error():
    """An unknown profile yields an error payload, not an exception."""
    out = server.validate_payment_scheme([], "definitely-not-a-profile")
    assert "error" in out


def test_schema_resource_returns_xsd_text_for_known_type():
    """The resource handler returns the bundled XSD text."""
    text = server.schema_resource("pain.001.001.09")
    assert "<?xml" in text or "<xs:schema" in text


def test_schema_resource_unknown_type_raises():
    """An unsupported type raises ``ValueError`` per MCP resource semantics."""
    with pytest.raises(ValueError):
        server.schema_resource("pain.999.999.99")


def test_build_payment_batch_prompt_mentions_message_type():
    """The prompt template names the requested message type."""
    prompt = server.build_payment_batch("pain.001.001.11")
    assert "pain.001.001.11" in prompt
    assert "get_input_schema" in prompt
    assert "validate_records" in prompt


def test_build_payment_batch_prompt_default_type():
    """The default prompt targets pain.001.001.09."""
    prompt = server.build_payment_batch()
    assert "pain.001.001.09" in prompt


_EXAMPLES = sorted(
    (Path(__file__).resolve().parents[1] / "examples").glob("[0-9]*.py")
)


def test_every_example_is_indexed():
    """examples/README.md lists every numbered example, with a link."""
    index = (_EXAMPLES[0].parent / "README.md").read_text(encoding="utf-8")
    missing = [p.name for p in _EXAMPLES if f"]({p.name})" not in index]
    assert _EXAMPLES and not missing, missing


@pytest.mark.parametrize("path", _EXAMPLES, ids=lambda path: path.name)
def test_example_scripts_run_without_error(path, capsys, monkeypatch):
    """Each example script imports and runs end-to-end.

    Catches breakage at the test-suite level instead of only when a
    human runs ``make examples``. ``sys.argv`` is reset to the script
    alone: under pytest it holds pytest's own arguments, which
    ``03_parse_bank_replies.py`` read as file paths (until 0.0.86 it
    parsed ``--cov=pain001_mcp`` and printed the error payload).
    """
    import importlib.util
    import sys

    monkeypatch.setattr(sys, "argv", [str(path)])
    spec = importlib.util.spec_from_file_location(
        f"_example_{path.stem}", path
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
        main_fn = getattr(module, "main", None)
        if callable(main_fn):
            result = main_fn()
            if asyncio.iscoroutine(result):
                asyncio.run(result)
    finally:
        sys.modules.pop(spec.name, None)
    assert capsys.readouterr().out


# ---------------------------------------------------------------------------
# New in v0.0.53: migrate / validate_xml / sanitize tools
# ---------------------------------------------------------------------------
def test_migrate_records_round_trip(sample_record):
    """Migrating a record across versions returns the migrated rows + summary."""
    result = server.migrate_records(
        records=[sample_record],
        from_version="pain.001.001.03",
        to_version="pain.001.001.09",
    )
    assert "error" not in result, result
    assert result["from"] == "pain.001.001.03"
    assert result["to"] == "pain.001.001.09"
    assert result["migrated"] == 1
    assert isinstance(result["records"], list)
    assert result["records"]


def test_migrate_records_unsupported_version_returns_error(sample_record):
    """An unknown version yields a structured error payload, not a raise."""
    result = server.migrate_records(
        records=[sample_record],
        from_version="pain.001.001.03",
        to_version="pain.999.999.99",
    )
    assert "error" in result


def test_validate_xml_against_schema_accepts_valid_doc(sample_record):
    """A freshly-generated XML validates against its bundled XSD."""
    xml = server.generate_message("pain.001.001.09", [sample_record])
    assert xml.lstrip().startswith("<?xml")
    out = server.validate_xml_against_schema(xml, "pain.001.001.09")
    assert out == {"valid": True, "message_type": "pain.001.001.09"}


def test_validate_xml_against_schema_rejects_garbage():
    """An invalid XML payload is rejected; ``error`` appears only when raised."""
    out = server.validate_xml_against_schema(
        "<not-pain001/>", "pain.001.001.09"
    )
    assert out["valid"] is False
    assert out["message_type"] == "pain.001.001.09"


def test_validate_xml_against_schema_unknown_type():
    """An unsupported message type returns an error dict, not an exception."""
    out = server.validate_xml_against_schema(
        "<?xml version='1.0'?><x/>", "pain.999.999.99"
    )
    assert "error" in out


def test_sanitize_to_iso20022_charset_passthrough_for_clean_input():
    """Already-valid input round-trips with ``changed=False``."""
    out = server.sanitize_to_iso20022_charset("Acme GmbH")
    assert out == {
        "value": "Acme GmbH",
        "sanitised": "Acme GmbH",
        "was_valid": True,
        "changed": False,
    }


def test_sanitize_to_iso20022_charset_transliterates_accents():
    """Accented input is transliterated and marked as ``changed``."""
    out = server.sanitize_to_iso20022_charset("Café Müller")
    assert out["changed"] is True
    assert out["was_valid"] is False
    # The exact transliteration is pain001's concern; the contract here
    # is that the sanitised form differs and is no longer the original.
    assert out["sanitised"] != "Café Müller"


def test_sanitize_default_charset_matches_swift_x_regression():
    """Omitting ``charset`` reproduces the pre-existing SWIFT-X behaviour.

    "Café & Résumé" under the basic X set: accents transliterate away and the
    Z-only ``&`` is dropped to a space (X does not permit ``&``).
    """
    out = server.sanitize_to_iso20022_charset("Café & Résumé")
    explicit_x = server.sanitize_to_iso20022_charset(
        "Café & Résumé", charset="SWIFT_X"
    )
    # Default == explicit SWIFT_X == the underlying library's X sanitiser.
    assert out == explicit_x
    assert out["sanitised"] == "Cafe   Resume"
    assert "&" not in out["sanitised"]
    assert out["changed"] is True
    assert out["was_valid"] is False


def test_sanitize_swift_x_strips_z_only_character():
    """Under SWIFT_X, a Z-only character (``@``) is stripped to a space."""
    out = server.sanitize_to_iso20022_charset("a@b", charset="SWIFT_X")
    assert out["sanitised"] == "a b"
    assert "@" not in out["sanitised"]
    assert out["changed"] is True
    assert out["was_valid"] is False


def test_sanitize_swift_z_preserves_z_only_but_strips_outside_both():
    """SWIFT_Z keeps the Z-only ``@`` yet still drops chars outside both sets.

    The accented ``é`` (outside both X and Z) transliterates to ``e``; the
    emoji (outside both) is replaced with a space; the Z-only ``@`` and ``&``
    survive because the Z set permits them.
    """
    out = server.sanitize_to_iso20022_charset(
        "a@b & café \U0001f600", charset="SWIFT_Z"
    )
    assert "@" in out["sanitised"]
    assert "&" in out["sanitised"]
    assert out["sanitised"] == "a@b & cafe  "
    assert "\U0001f600" not in out["sanitised"]
    assert out["changed"] is True
    assert out["was_valid"] is False


def test_sanitize_swift_z_passthrough_for_clean_extended_input():
    """A value already inside the Z set round-trips unchanged under SWIFT_Z."""
    out = server.sanitize_to_iso20022_charset(
        "A&B @ #1 (x_y)", charset="SWIFT_Z"
    )
    assert out == {
        "value": "A&B @ #1 (x_y)",
        "sanitised": "A&B @ #1 (x_y)",
        "was_valid": True,
        "changed": False,
    }


def test_sanitize_return_shape_is_stable_across_charsets():
    """Both charsets return the same 4-key dict shape (no schema drift)."""
    keys = {"value", "sanitised", "was_valid", "changed"}
    x_out = server.sanitize_to_iso20022_charset("test", charset="SWIFT_X")
    z_out = server.sanitize_to_iso20022_charset("test", charset="SWIFT_Z")
    assert set(x_out) == keys
    assert set(z_out) == keys


# ---------------------------------------------------------------------------
# New in v0.0.55: convert_mt101 (legacy SWIFT MT101 -> pain.001 records)
# ---------------------------------------------------------------------------
# A two-transaction MT101 (Request for Transfer). Sequence A carries the
# shared ordering customer (:50H:) and account-servicing bank (:52A:); each
# :21: opens a repeating sequence-B transfer. Mirrors the multi-transaction
# fixture in the pain001-loader-mt101 test-suite.
_MULTI_MT101 = (
    ":20:MSGREF2026070901\n"
    ":21R:CUSTREF-A\n"
    ":50H:/DE89370400440532013000\n"
    "GLOBAL IMPORTS GMBH\n"
    "100 HAFEN STRASSE\n"
    "HAMBURG\n"
    ":52A:DEUTDEFF\n"
    ":30:260712\n"
    ":21:TXN-REF-0001\n"
    ":32B:EUR12345,67\n"
    ":57A:CHASUS33\n"
    ":59:/GB29NWBK60161331926819\n"
    "ACME TRADING LTD\n"
    "1 CORPORATE AVENUE\n"
    "LONDON\n"
    ":70:INVOICE 998877\n"
    ":71A:SHA\n"
    ":21:TXN-REF-0002\n"
    ":32B:USD5000,00\n"
    ":57A:BOFAUS3N\n"
    ":59:/FR1420041010050500013M02606\n"
    "LES FLEURS SARL\n"
    ":70:CONTRACT 445566\n"
    ":71A:OUR\n"
)


def test_convert_mt101_returns_one_record_per_transaction():
    """A two-transfer MT101 yields two flat pain.001 records, in order."""
    records = server.convert_mt101(_MULTI_MT101)
    assert isinstance(records, list)
    assert len(records) == 2
    assert [r["payment_id"] for r in records] == [
        "TXN-REF-0001",
        "TXN-REF-0002",
    ]


def test_convert_mt101_maps_expected_per_record_fields():
    """Per-transaction amounts/currencies and shared debtor fields map through."""
    first, second = server.convert_mt101(_MULTI_MT101)
    # Group-header fields are repeated on every record.
    assert first["nb_of_txs"] == second["nb_of_txs"] == 2
    assert first["ctrl_sum"] == second["ctrl_sum"] == 17345.67
    assert first["payment_method"] == "TRF"
    # Sequence-A ordering customer applies to both transactions.
    for record in (first, second):
        assert record["debtor_name"] == "GLOBAL IMPORTS GMBH"
        assert record["debtor_account_IBAN"] == "DE89370400440532013000"
        assert record["debtor_agent_BIC"] == "DEUTDEFF"
    # Each transaction keeps its own :32B: amount/currency and creditor.
    assert (first["payment_amount"], first["currency"]) == (12345.67, "EUR")
    assert first["creditor_name"] == "ACME TRADING LTD"
    assert (second["payment_amount"], second["currency"]) == (5000.0, "USD")
    assert second["creditor_name"] == "LES FLEURS SARL"


def test_convert_mt101_records_are_schema_valid():
    """The KEY proof: converted records validate against pain.001.001.09.

    Feeds ``convert_mt101``'s output straight into the server's own
    ``validate_records`` tool — the exact hand-off an agent performs.
    """
    records = server.convert_mt101(_MULTI_MT101)
    for record in records:
        report = server.validate_records("pain.001.001.09", [record])
        assert report["valid"] is True
        assert report["total"] == 1
        assert report["valid_count"] == 1
        assert report["errors"] == []


def test_mt101_transfers_with_different_charges_need_two_files():
    """The two transfers carry SHA and OUR charges: two PmtInf blocks.

    One pain.001 file carries one PmtInf, so validation refuses the pair
    as generation does (pain001 >= 0.0.81) instead of passing a batch the
    generator would reject.
    """
    records = server.convert_mt101(_MULTI_MT101)
    report = server.validate_records("pain.001.001.09", records)
    assert set(report) == {"error"}
    assert "charge_bearer (row 1 vs row 2)" in report["error"]
    generated = json.loads(server.generate_message("pain.001.001.09", records))
    assert generated["error"] == report["error"]


def test_convert_mt101_malformed_payload_returns_error():
    """A payload missing a mandatory field returns an ``{"error": ...}`` dict."""
    out = server.convert_mt101(":20:REF\n:30:260712\n")
    assert isinstance(out, dict)
    assert "error" in out


def test_server_json_manifest_conforms_to_mcp_registry_schema():
    """Assert server.json description adheres to the MCP Registry 100-character limit."""
    root = Path(__file__).resolve().parents[1]
    if (
        not (root / "server.json").exists()
        and (root.parent / "server.json").exists()
    ):
        root = root.parent
    manifest_path = root / "server.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert "description" in data
    assert 1 <= len(data["description"]) <= 100
    assert data["name"] == "io.github.sebastienrousseau/pain001-mcp"
    assert data.get("version")
    assert len(data.get("packages", [])) == 1
    assert data["packages"][0]["registryType"] == "pypi"
    assert data["packages"][0]["identifier"] == "pain001-mcp"
    readme_path = root / "README.md"
    assert (
        "mcp-name: io.github.sebastienrousseau/pain001-mcp"
        in readme_path.read_text(encoding="utf-8")
    )


# ---------------------------------------------------------------------------
# Payment simulation
# ---------------------------------------------------------------------------
def test_simulate_payment_batch_valid_record(sample_record):
    """A valid batch simulates cleanly with control sums and counts."""
    res = server.simulate_payment_batch(
        "pain.001.001.09", [json_safe_record(sample_record)]
    )
    assert res["valid"] is True
    assert res["total"] == 1
    assert res["valid_count"] == 1
    assert res["control_sum_by_currency"] == {"EUR": "100.00"}
    assert res["unique_debtors"] == 1
    assert res["unique_creditors"] == 1
    assert res["duplicates"] == []
    assert res["schema_errors"] == []
    assert res["scheme_violations"] == []


def test_simulate_payment_batch_with_scheme_profile(sample_record):
    """Simulating with a scheme profile runs scheme rulebook validation."""
    res = server.simulate_payment_batch(
        "pain.001.001.09",
        [json_safe_record(sample_record)],
        scheme="sepa-sct",
    )
    assert res["valid"] is True
    assert res["scheme_violations"] == []


def test_simulate_payment_batch_multi_currency(sample_record):
    """Control sums are aggregated per currency with two decimals."""
    rec1 = json_safe_record(sample_record)
    rec2 = dict(rec1)
    rec2["id"] = "MSG-0002"
    rec2["payment_id"] = "PAY-0002"
    rec2["currency"] = "USD"
    rec2["payment_currency"] = "USD"
    rec2["payment_amount"] = 50.5
    res = server.simulate_payment_batch("pain.001.001.09", [rec1, rec2])
    assert res["control_sum_by_currency"] == {
        "EUR": "100.00",
        "USD": "50.50",
    }
    assert res["total"] == 2


def test_simulate_payment_batch_detects_duplicate_transactions(sample_record):
    """Intra-batch duplicate transactions are detected and invalidate batch."""
    rec1 = json_safe_record(sample_record)
    rec2 = dict(rec1)
    rec2["id"] = "MSG-0002"
    rec2["payment_id"] = "PAY-0002"
    res = server.simulate_payment_batch("pain.001.001.09", [rec1, rec2])
    assert res["valid"] is False
    assert len(res["duplicates"]) == 1
    assert res["duplicates"][0]["row"] == 1
    assert res["duplicates"][0]["matching_row"] == 0
    assert res["duplicates"][0]["amount"] == "100.00"


def test_simulate_payment_batch_schema_errors():
    """Schema errors are reported and batch is marked invalid."""
    res = server.simulate_payment_batch("pain.001.001.09", [{}])
    assert res["valid"] is False
    assert res["valid_count"] == 0
    assert len(res["schema_errors"]) > 0


def test_simulate_payment_batch_invalid_scheme_profile(sample_record):
    """An unsupported scheme profile returns an error dict."""
    res = server.simulate_payment_batch(
        "pain.001.001.09",
        [json_safe_record(sample_record)],
        scheme="unknown-rail",
    )
    assert "error" in res


def test_simulate_payment_batch_invalid_message_type(sample_record):
    """An invalid message type returns an error dict."""
    res = server.simulate_payment_batch(
        "pain.999.001.01", [json_safe_record(sample_record)]
    )
    assert "error" in res


def test_simulate_payment_batch_empty_records():
    """An empty batch is refused, as the CLI refuses a file with no rows."""
    res = server.simulate_payment_batch("pain.001.001.09", [])
    assert res == {"error": "Empty data list provided."}


def test_simulate_payment_batch_non_numeric_amount():
    """Non-numeric amount is handled gracefully and flagged by schema."""
    bad_rec = {
        "id": "MSG-1",
        "date": "2026-01-15T10:30:00",
        "initiator_name": "Acme",
        "payment_information_id": "PMT-1",
        "payment_method": "TRF",
        "batch_booking": False,
        "requested_execution_date": "2026-01-20",
        "debtor_name": "Acme",
        "debtor_account_IBAN": "DE89370400440532013000",
        "debtor_agent_BIC": "DEUTDEFFXXX",
        "charge_bearer": "SLEV",
        "payment_id": "PAY-1",
        "payment_amount": "invalid-amount",
        "currency": "EUR",
        "creditor_name": "NatWest",
        "creditor_account_IBAN": "GB29NWBK60161331926819",
        "creditor_agent_BIC": "NWBKGB2LXXX",
        "remittance_information": "Test",
    }
    res = server.simulate_payment_batch("pain.001.001.09", [bad_rec])
    assert res["valid"] is False
    assert res["control_sum_by_currency"] == {}
    assert len(res["schema_errors"]) > 0


def test_simulate_payment_batch_multiple_duplicates(sample_record):
    """Multiple matching rows are all tracked against the original row."""
    rec1 = json_safe_record(sample_record)
    rec2 = dict(rec1)
    rec2["id"] = "MSG-2"
    rec3 = dict(rec1)
    rec3["id"] = "MSG-3"
    res = server.simulate_payment_batch("pain.001.001.09", [rec1, rec2, rec3])
    assert res["valid"] is False
    assert len(res["duplicates"]) == 2
    assert res["duplicates"][0]["row"] == 1
    assert res["duplicates"][0]["matching_row"] == 0
    assert res["duplicates"][1]["row"] == 2
    assert res["duplicates"][1]["matching_row"] == 0


def test_simulate_payment_batch_missing_accounts_not_duplicates():
    """Rows with missing accounts are not flagged as duplicates of each other."""
    rec1 = {"id": "MSG-1", "payment_amount": 10.0, "currency": "EUR"}
    rec2 = {"id": "MSG-2", "payment_amount": 10.0, "currency": "EUR"}
    res = server.simulate_payment_batch("pain.001.001.09", [rec1, rec2])
    assert res["duplicates"] == []
    assert res["unique_debtors"] == 0
    assert res["unique_creditors"] == 0


def test_simulate_payment_batch_amount_type_error():
    """An unparseable amount causing TypeError/InvalidOperation is handled."""
    rec = {
        "id": "MSG-1",
        "date": "2026-01-15T10:30:00",
        "payment_amount": [10.0],
        "currency": "EUR",
        "debtor_account_IBAN": "DE89370400440532013000",
        "creditor_account_IBAN": "GB29NWBK60161331926819",
    }
    res = server.simulate_payment_batch("pain.001.001.09", [rec])
    assert res["control_sum_by_currency"] == {}
    assert res["duplicates"] == []


def test_simulate_payment_batch_missing_currency_does_not_sum():
    """A record with amount but empty currency is not added to control sums."""
    rec = {"id": "MSG-1", "payment_amount": 50.0}
    res = server.simulate_payment_batch("pain.001.001.09", [rec])
    assert res["control_sum_by_currency"] == {}
