<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com> -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# 0005. Consolidate the MCP tool surface to 24 tools

- **Status:** Accepted
- **Date:** 2026-12-11
- **Deciders:** maintainer

## Context

`pain001-mcp` grew to 30 registered MCP tools across releases `0.0.52` through
`0.0.82`. Quality auditing on Glama (`MCP-SERVER-STANDARD.md` section 4)
showed that Server Coherence penalized surfaces above 25 tools, because
language models pay extra context tokens and disambiguation cost when a list
call and its corresponding detail call are split across separate single-purpose
tools.

## Options considered

1. Keep all 30 tools unchanged and accept the coherence penalty and larger
   per-turn tool schema budget.
2. Split `pain001-mcp` into two separate MCP server packages, forcing users to
   configure and run two processes for one payment workflow.
3. Fold six closely related read-only discovery/detail helpers into four
   parameterised tools (`get_input_schema`, `validate_payment_scheme`,
   `list_corpus_files` / `get_corpus_file`, and `project_face`), keeping one
   cohesive 24-tool server with zero capability loss.

## Decision

Option 3. Six read-only helpers fold into parameterised arguments with
backward-compatible defaults for existing primary calls:

- `get_required_fields` and `inspect_template` become
  `get_input_schema(message_type, section="required" | "columns")`.
- `list_scheme_profiles` becomes `validate_payment_scheme()` with `records`
  omitted.
- `get_corpus_provenance` becomes
  `get_corpus_file(..., detail="provenance" | "both")`.
- `get_corpus_coverage` becomes
  `list_corpus_files(..., include_coverage=True)`.
- `list_faces` becomes `project_face()` with `xml_content` and `face` omitted.

## Consequences

The server registers 24 tools (`<= 25`), every tool retains a `TypedDict`
output schema and full MCP annotations, and `DEPRECATIONS.md` plus
`docs/MIGRATION.md` document every folded name and its parameterised call.
`scripts/check_api.py` (`make api`) locks the consolidated public Python API
baseline against unintentional future breakage.
