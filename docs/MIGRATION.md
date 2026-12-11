<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com> -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Migration guide

How to move to `pain001-mcp` `0.0.97+` from earlier `pain001-mcp` releases,
from the in-tree `pain001` CLI or MCP surface, or from legacy SWIFT MT101
workflows.

## 1. Upgrading from `pain001-mcp` `<= 0.0.96` to `0.0.97`

Release `0.0.97` reduces the registered MCP surface from 30 tools to 24 tools
(ADR 0005 and
[`DEPRECATIONS.md`](https://github.com/sebastienrousseau/pain001-mcp/blob/main/DEPRECATIONS.md))
so language-model tool selection stays under the 25-tool coherence ceiling.
Every capability remains available through parameterised arguments on four
existing tools.

### Required fields and CSV template columns (`get_input_schema`)

Before (`<= 0.0.96`):

```python
required = server.get_required_fields("pain.001.001.09")
columns = server.inspect_template("pain.001.001.09")
schema = server.get_input_schema("pain.001.001.09")
```

After (`>= 0.0.97`):

```python
required = server.get_input_schema("pain.001.001.09", section="required")["required"]
columns = server.get_input_schema("pain.001.001.09", section="columns")
schema = server.get_input_schema("pain.001.001.09")
```

### Scheme profile discovery (`validate_payment_scheme`)

Before (`<= 0.0.96`):

```python
profiles = server.list_scheme_profiles()
verdict = server.validate_payment_scheme(records, profile="sepa-sct")
```

After (`>= 0.0.97`):

```python
profiles = server.validate_payment_scheme()
verdict = server.validate_payment_scheme(records, profile="sepa-sct")
```

### Example corpus provenance and schema coverage (`get_corpus_file`, `list_corpus_files`)

Before (`<= 0.0.96`):

```python
sidecar = server.get_corpus_provenance("gb.fps.single", "pain.001.001.09")
coverage = server.get_corpus_coverage("pain.001.001.13")
```

After (`>= 0.0.97`):

```python
sidecar = server.get_corpus_file(
    "gb.fps.single", "pain.001.001.09", detail="provenance"
)["provenance"]
coverage = server.list_corpus_files(
    version="pain.001.001.13", include_coverage=True
)["coverage"]
```

Pass `detail="both"` to `get_corpus_file` to retrieve `"xml"` and
`"provenance"` in one call.

### Target-standard faces (`project_face`)

Before (`<= 0.0.96`):

```python
faces = server.list_faces()
projected = server.project_face(xml_text, "berlin_group")
```

After (`>= 0.0.97`):

```python
faces = server.project_face()
projected = server.project_face(xml_text, "berlin_group")
```

## 2. Migrating from the core `pain001` CLI or in-tree MCP server

`pain001` ships a minimal in-tree MCP surface (`pain001 mcp`) for basic
generation, whereas `pain001-mcp` exposes the full 24-tool agent workflow
(corpus inspection, face projections, MT101 conversion, bank-reply parsing,
record-fix suggestions, and dual-control batch staging):

1. Install `pain001-mcp` (`python -m pip install pain001-mcp`).
2. Point your MCP client command at `pain001-mcp` instead of `pain001`.
3. Existing `validate_records` and `generate_message` payloads share the exact
   same validation ladder and `P001-E...` error codes as `pain001 validate` and
   `pain001 generate`.

## 3. Migrating from SWIFT MT101 scripts

To convert legacy SWIFT MT101 (*Request for Transfer*) payloads to ISO 20022
`pain.001.001.09`:

1. Call `convert_mt101(mt101_text)` to parse sequence A and repeating sequence
   B blocks into flat payment records.
2. Call `validate_records("pain.001.001.09", records)` and
   `validate_payment_scheme(records, profile="cbpr-plus")` (or `"sepa-sct"`).
3. Call `generate_message("pain.001.001.09", records)` to emit XSD-validated
   XML.
