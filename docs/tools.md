<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Tool catalogue

Every tool the server registers, with the description an agent sees and the
arguments it accepts. Generated from the running server by
`scripts/tool_catalogue.py`; CI fails if this file drifts from the code.

24 tools. Every one returns JSON; a failure is an `{"error": ...}`
payload, never an exception.

## `list_message_types`

List every supported ISO 20022 pain message type and its human name.

Arguments: none

## `get_input_schema`

Inspect a message type's input contract: JSON Schema, required fields, or CSV columns.

Arguments: `message_type`, `section` (optional)

## `validate_records`

Validate flat records the way the pain001 CLI and REST API do.

Arguments: `message_type`, `records`, `identifier_checks` (optional)

## `suggest_record_fix`

Suggest deterministic, review-only fixes to non-financial fields.

Arguments: `record`, `validation_error`, `message_type` (optional)

## `validate_identifier`

Validate a single financial identifier (IBAN or BIC).

Arguments: `kind`, `value`

## `generate_message`

Generate a validated ISO 20022 pain XML message from in-memory records.

Arguments: `message_type`, `records`, `identifier_checks` (optional)

## `list_supported_formats`

List the on-disk data formats the pain001 loader can read.

Arguments: none

## `generate_message_async`

Generate validated pain XML off the event loop, for large batches.

Arguments: `message_type`, `records`, `identifier_checks` (optional)

## `generate_message_from_file`

Generate validated pain XML from a payment data file on the local disk.

Arguments: `message_type`, `data_file_path`

## `parse_camt053`

Parse a camt.053 bank-statement XML file on disk into structured data.

Arguments: `xml_file_path`, `xsd_file_path` (optional)

## `parse_pain002`

Parse a pain.002 payment-status report file on disk into structured data.

Arguments: `xml_file_path`, `xsd_file_path` (optional)

## `validate_payment_scheme`

List supported scheme rulebook profiles, or validate records against one.

Arguments: `records` (optional), `profile` (optional)

## `simulate_payment_batch`

Simulate and pre-flight a payment batch before XML generation.

Arguments: `message_type`, `records`, `scheme` (optional)

## `migrate_records`

Migrate flat payment records between two pain.001 schema versions.

Arguments: `records`, `from_version`, `to_version`

## `validate_xml_against_schema`

Validate a raw pain.001 / pain.008 XML string against its official XSD.

Arguments: `xml_content`, `message_type`

## `sanitize_to_iso20022_charset`

Sanitise one free-text field to a SWIFT / ISO 20022 character set.

Arguments: `value`, `charset` (optional)

## `convert_mt101`

Convert a legacy SWIFT MT101 message into pain.001-ready records.

Arguments: `mt101_text`

## `list_corpus_files`

List example corpus files, and optionally an edition's XSD coverage report.

Arguments: `kind` (optional), `country` (optional), `version` (optional), `include_coverage` (optional)

## `get_corpus_file`

Return a validated corpus example file's XML, provenance sidecar, or both.

Arguments: `scenario_id`, `version`, `variant` (optional), `detail` (optional)

## `project_face`

List supported target faces, or project a pain.001 XML document into one.

Arguments: `xml_content` (optional), `face` (optional), `version` (optional), `bindings` (optional)

## `check_payment_file`

Check an existing pain.001 or pain.008 file, as ``pain001 check`` does.

Arguments: `xml_content`, `scheme` (optional), `schematron` (optional)

## `stage_payment_batch`

Stage a payment batch for simulation and a confirmed commit.

Arguments: `message_type`, `records`, `scheme` (optional)

## `simulate_clearing`

Simulate settlement and clearing network execution for a staged batch.

Arguments: `stage_id`, `clearing_system` (optional)

## `commit_payment_batch`

Commit a staged payment batch with its confirmation token.

Arguments: `stage_id`, `confirmation_token`, `output_file_path` (optional)
