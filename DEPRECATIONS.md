<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com> -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Deprecations

Changes to registered MCP tool names and public Python entry points in
`pain001-mcp`, recorded with their direct replacements. See
[docs/MIGRATION.md](docs/MIGRATION.md) for full call examples.

## 0.0.97 (2026-12-11): 30 tools consolidated to 24 tools

To satisfy the portfolio 25-tool coherence ceiling (`MCP-SERVER-STANDARD.md`
section 4), six single-purpose read-only inspection helpers were folded into
parameterised sibling tools without losing any capability:

| Folded tool (`<= 0.0.96`) | Parameterised replacement (`>= 0.0.97`) | Notes |
| :--- | :--- | :--- |
| `get_required_fields(message_type)` | `get_input_schema(message_type, section="required")` | Returns `{"message_type": ..., "required": [...]}` or `{"error": ...}`. |
| `inspect_template(message_type)` | `get_input_schema(message_type, section="columns")` | Returns `{"message_type": ..., "columns": [...]}` or `{"error": ...}`. |
| `list_scheme_profiles()` | `validate_payment_scheme()` (omit `records`) | Returns `{"count": ..., "profiles": [...]}` when `records` is omitted. |
| `get_corpus_provenance(scenario_id, version, variant)` | `get_corpus_file(scenario_id, version, variant, detail="provenance")` | Pass `detail="both"` to receive `xml` and `provenance` together. |
| `get_corpus_coverage(version)` | `list_corpus_files(version=version, include_coverage=True)` | Attaches `"coverage"` alongside `"count"` and `"files"`. |
| `list_faces()` | `project_face()` (omit `xml_content` and `face`) | Returns `{"count": ..., "faces": [...]}` when both arguments are omitted. |
