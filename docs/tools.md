<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Tool catalogue

Every tool the server registers, with the description an agent sees and the
arguments it accepts. Generated from the running server by
`scripts/tool_catalogue.py`; CI fails if this file drifts from the code.

24 tools. Every one returns JSON; a failure is an `{"error": ...}`
payload, never an exception.

## `list_message_types`

List every supported ISO 20022 pain.001 and pain.008 message type code alongside its official human display name (for example 'pain.001.001.09' or 'pain.008.001.08'). Call this first to discover valid message_type identifiers; pass a chosen type to get_input_schema for field contracts or call list_supported_formats for on-disk loader extensions. Pure in-memory lookup returning {"message_type", "name"} rows with no external I/O.

Arguments: none

## `get_input_schema`

Inspect the flat-record input contract for an ISO 20022 message_type (such as 'pain.001.001.09' or family alias 'pain.001'). Select section='schema' (default) for the full JSON Schema with types and patterns, section='required' for mandatory field names only, or section='columns' for ordered CSV template headers. Call list_message_types to discover types, or pass assembled rows to validate_records; unsupported types or sections return {"error": ...} without raising.

Arguments: `message_type`, `section` (optional)

## `validate_records`

Validate in-memory flat payment dictionaries against an ISO 20022 message_type ('pain.001.001.09', 'pain.008.001.08', or alias 'pain.001') for required fields, amounts, dates, single-batch consistency, JSON Schema rules, and IBAN/BIC checksums (set identifier_checks=False to skip IBAN/BIC checks). Runs on copies without mutating caller dicts, rejects batch-level contract or identifier faults upfront (valid_count=0), otherwise checks every row in one pass and returns {"valid", "total", "valid_count", "errors"} with row, line, path, and P001-E... codes (or {"error": ...} for empty batches or unknown types). Prefer this for pre-generation row checks; see validate_payment_scheme for rail rulebooks, check_payment_file for existing XML documents, or validate_identifier for one IBAN/BIC.

Arguments: `message_type`, `records`, `identifier_checks` (optional)

## `suggest_record_fix`

Suggest deterministic, review-only patches for non-financial fields on a single flat payment record given one validation_error dict (carrying field/path and rule/code keys from validate_records) and a message_type schema. Never alters input dicts and strictly refuses autofixes on financial or routing fields (IBANs, BICs, account numbers, amounts, currencies), returning candidate patches, a cannot_autofix reason, or {"error": ...}. Apply accepted patches yourself and re-verify with validate_records or sanitize_to_iso20022_charset.

Arguments: `record`, `validation_error`, `message_type` (optional)

## `validate_identifier`

Validate a single financial routing identifier string by running ISO 13616 mod-97 country-length checks when kind='iban' or ISO 9362 8/11-character structural checks when kind='bic' (case-insensitive). Pure in-memory check returning {"kind", "value", "valid"} plus a diagnostic "error" reason when invalid or kind is unsupported. Choose this for standalone IBAN/BIC verification; for whole payment batches, validate_records and validate_payment_scheme check all embedded identifiers in one call.

Arguments: `kind`, `value`

## `generate_message`

Render an XSD-validated ISO 20022 pain.001 or pain.008 XML string synchronously from in-memory flat payment dicts for message_type (such as 'pain.001.001.09' or alias 'pain.001'). Normalizes ergonomic aliases ('amount'/'currency', bare 'YYYY-MM-DD' dates, boolean batch_booking), computes transaction counts and control sums, runs full row and IBAN/BIC validation (unless identifier_checks=False), and verifies the output against the official XSD without writing to disk; on any fault, returns a JSON string {"error": ..., "issues": [...]} listing all findings at once. Choose this for interactive in-memory batches; prefer generate_message_async for large batches off the event loop, generate_message_from_file for local data files, or stage_payment_batch for dual-control file commits.

Arguments: `message_type`, `records`, `identifier_checks` (optional)

## `list_supported_formats`

List every on-disk payment data format and file extension (.csv, .db, .json, .jsonl, .parquet) accepted by generate_message_from_file. Use this to check which local file types the loader reads (noting Parquet requires the pain001[parquet] extra); for ISO 20022 XML message editions, call list_message_types. Pure in-memory lookup returning {"id", "name", "extension"} entries with no filesystem access.

Arguments: none

## `generate_message_async`

Render an XSD-validated ISO 20022 pain.001 or pain.008 XML string in a background worker thread so large in-memory record batches do not block concurrent requests on the asyncio event loop. Accepts the same record aliases, message_type values, and identifier_checks flag as generate_message, validates every row and the emitted XML against the official XSD without writing files, and returns either the XML string or a JSON {"error": ..., "issues": [...]} payload listing all findings. Choose generate_message for small interactive batches, or generate_message_from_file when rows live on disk.

Arguments: `message_type`, `records`, `identifier_checks` (optional)

## `generate_message_from_file`

Generate an XSD-validated ISO 20022 pain XML string from a payment data file on disk (.csv, .db, .json, .jsonl, or .parquet; see list_supported_formats) confined under the working directory for message_type. Enforces path-confinement, row-contract, IBAN/BIC, JSON Schema, and XSD checks without writing output files, reporting CSV or source line numbers inside a JSON {"error": ..., "issues": [...]} string on failure. Choose this when payment rows reside on disk; for in-memory dicts, prefer generate_message or generate_message_async.

Arguments: `message_type`, `data_file_path`

## `parse_camt053`

Parse a camt.053 bank-to-customer account statement XML file from local disk (xml_file_path) into structured statement headers, balances, and booked transaction entries. Optionally validates against a local camt.053 XSD (xsd_file_path) first, enforces read-only path guards, and returns structured JSON (including multi-statement payloads under "statements") or {"error": ...} on missing files, malformed XML, or XSD mismatches. Choose this for settled bank statements; for per-payment acceptance or rejection acknowledgements choose parse_pain002, and for pain.001 or pain.008 initiation XML checks see check_payment_file.

Arguments: `xml_file_path`, `xsd_file_path` (optional)

## `parse_pain002`

Parse a pain.002 customer payment status report XML file from local disk (xml_file_path) into structured group-header statuses, per-transaction acceptance or rejection codes, and status reasons. Optionally validates against a local pain.002 XSD (xsd_file_path) first, reads strictly through path-guarded local I/O, and returns structured JSON or {"error": ...} on missing paths, invalid XML, or schema violations without raising exceptions. Choose this for bank submission acknowledgements; for settled account statements choose parse_camt053, and for pain.001 or pain.008 XML validation choose check_payment_file or validate_xml_against_schema.

Arguments: `xml_file_path`, `xsd_file_path` (optional)

## `validate_payment_scheme`

List scheme profiles if records is omitted, or check flat payment dicts against profile rules ('sepa-sct'), returning all violations or {"error": ...}. See validate_records for schema checks.

Arguments: `records` (optional), `profile` (optional)

## `simulate_payment_batch`

Stateless dry run on flat payment dicts: checks schema and scheme rules, totals amounts by currency, and flags duplicate rows (or {"error": ...}). For token-gated commits, see stage_payment_batch.

Arguments: `message_type`, `records`, `scheme` (optional)

## `migrate_records`

Transform in-memory flat payment record dicts from one pain.001 edition (from_version, e.g. 'pain.001.001.03') to another (to_version, e.g. 'pain.001.001.09'), mapping renamed elements and synthesising or dropping edition-specific fields on copies. Pure in-memory conversion returning {"records", "migrated", "from", "to"}, or {"error": ...} when an edition is unsupported. Verify migrated rows with validate_records and render XML with generate_message; to convert legacy SWIFT MT101 text, see convert_mt101.

Arguments: `records`, `from_version`, `to_version`

## `validate_xml_against_schema`

Validate an in-memory pain.001 or pain.008 XML string strictly against the bundled official ISO 20022 XSD for the specified message_type (such as 'pain.001.001.09'). Pure closed-world XSD structural check with no filesystem I/O, returning {"valid": bool, "message_type": str} plus an "error" diagnostic when valid is False or message_type is unknown. Choose check_payment_file when you also need cross-element business rules, scheme profiles, or automatic namespace detection; for pre-XML flat records, see validate_records.

Arguments: `xml_content`, `message_type`

## `sanitize_to_iso20022_charset`

Transliterate a single free-text string (such as a party name or remittance line) into an ISO 20022 or SWIFT Latin character set by NFKD-decomposing accents (for example e-acute to e) and replacing remaining disallowed characters with spaces. Pick charset='SWIFT_X' (default basic letters, digits, space, and standard punctuation) or charset='SWIFT_Z' (extended narrative punctuation adding symbols like @, &, and #, while still excluding vertical bars and closing braces). Pure in-memory operation returning {"value", "sanitised", "was_valid", "changed"} for caller review; for full-batch charset compliance, see validate_payment_scheme or suggest_record_fix.

Arguments: `value`, `charset` (optional)

## `convert_mt101`

Parse a legacy SWIFT MT101 Request for Transfer text payload (either a bare ':tag:' field block or a '{4:...-}' envelope with one or more Sequence-B transfers) into flat pain.001 record dicts. Applies Sequence-A header defaults across each Sequence-B transaction in memory without touching the filesystem, returning one dict per transfer or {"error": ...} if mandatory tags (:20:, :30:, :21:, :32B:, beneficiary) are missing. Pass the resulting records to validate_records and generate_message; for pain.001 edition upgrades, see migrate_records.

Arguments: `mt101_text`

## `list_corpus_files`

Discover bundled, pre-validated ISO 20022 example XML files by filtering on kind ('market' for realistic country scenarios, 'coverage' for synthetic XSD-branch fixtures, or None for both), two-letter country ('GB', 'CH'), and message version ('pain.001.001.09'). Note the difference: kind='coverage' lists synthetic XML fixture files, whereas include_coverage=True (which requires version, e.g. 'pain.001.001.13') attaches that edition's XSD element-path and choice-branch coverage report. Pure read-only lookup returning {"count", "files", "coverage"?} or {"error": ...}; pass a discovered scenario_id and version to get_corpus_file to fetch its XML or provenance.

Arguments: `kind` (optional), `country` (optional), `version` (optional), `include_coverage` (optional)

## `get_corpus_file`

Retrieve a bundled ISO 20022 market example discovered via list_corpus_files (for example scenario_id='gb.chaps.property-purchase', version='pain.001.001.09', optional bank variant). Set detail='xml' (default) for the validated XML string, detail='provenance' for its SHA-256, rule sources, confidence tier, and validation-ladder record, or detail='both' for both payloads together. Closed-world read-only lookup over packaged fixtures returning {"error": ...} on unknown scenarios; to validate your own XML document, choose check_payment_file.

Arguments: `scenario_id`, `version`, `variant` (optional), `detail` (optional)

## `project_face`

List supported payment API projection faces when called with no arguments, or project an in-memory pain.001 XML string into a target standard ('berlin_group', 'uk_open_banking', or 'iso_2018') with optional bindings. Closed-world read-only transform that refuses XML entities, never invents missing mandatory fields, and returns {"face", "version", "payload", "loss_report"} listing unmapped paths, or {"error": ...} on incomplete inputs. For XML validity checks, see check_payment_file or validate_xml_against_schema.

Arguments: `xml_content` (optional), `face` (optional), `version` (optional), `bindings` (optional)

## `check_payment_file`

Verify an in-memory pain.001 or pain.008 XML string across auto-detected XSD, cross-element rules, and optional scheme or Schematron presets, returning all findings at once or {"error": ...} (DTDs refused). See validate_xml_against_schema, validate_records, or parse_pain002.

Arguments: `xml_content`, `scheme` (optional), `schematron` (optional)

## `stage_payment_batch`

Stage validated payment dicts in memory (1h TTL) with risk/fee scores, XML SHA-256, and a confirmation_token (or {"error": ...}). Step 1 for simulate_clearing and commit_payment_batch.

Arguments: `message_type`, `records`, `scheme` (optional)

## `simulate_clearing`

Simulate clearing-rail eligibility, currency/BIC/IBAN routing rules, and settlement cut-off windows ('EPC-SEPA', 'FedNow', 'US-ACH', 'SWIFT-MX', 'CHAPS', or 'BACS') against an uncommitted stage_id created by stage_payment_batch. Pure read-only check that leaves the staged batch and its confirmation_token intact, returning {"clearing_status": "ACCEPTED" or "REJECTED", "settlement_window", "checks"} or {"error": ...} if stage_id is unknown, expired, or committed. Run stage_payment_batch first to obtain stage_id, or choose simulate_payment_batch for stateless pre-flight checks without staging; finalize approved batches with commit_payment_batch.

Arguments: `stage_id`, `clearing_system` (optional)

## `commit_payment_batch`

Finalize an uncommitted payment batch from stage_payment_batch by verifying its stage_id and single-use confirmation_token in constant time, marking the batch committed, and optionally writing its XSD-validated .xml file atomically inside the confined output directory (output_file_path under PAIN001_MCP_OUTPUT_DIR or working directory). Non-idempotent terminal step: committing consumes the staged order so subsequent commits or simulate_clearing calls on that stage_id return {"error": ...} (expired, missing, invalid-token, or path-escape calls also return {"error": ...} without writing). Run stage_payment_batch first (and optionally simulate_clearing), or prefer simulate_payment_batch and generate_message when no disk commit gate is needed.

Arguments: `stage_id`, `confirmation_token`, `output_file_path` (optional)
