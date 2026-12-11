<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# pain001-mcp examples

Runnable, self-contained examples for the pain001 MCP server. Each one
checks its own result and exits non-zero on a wrong one; CI and
`make examples` run them all. Run any of them from the repository root:

```sh
python examples/<name>.py
```

| Example | Demonstrates |
| --------- | -------------- |
| [`01_mcp_tools.py`](01_mcp_tools.py) | Calling the MCP tools in-process - `list_message_types`, `validate_identifier`, and `generate_message` |
| [`02_validate_pipeline.py`](02_validate_pipeline.py) | Chaining `get_input_schema(..., section="required")`, `validate_records`, and `validate_identifier` to surface every problem before generating XML |
| [`03_parse_bank_replies.py`](03_parse_bank_replies.py) | Parsing a `camt.053` statement and a `pain.002` status report via the MCP tools (uses the bundled fixtures by default) |
| [`04_corpus_tools.py`](04_corpus_tools.py) | The example-corpus tools (`list_corpus_files` with `include_coverage`, `get_corpus_file` with `detail="xml"` and `detail="provenance"`), including the error payload an older pain001 returns |
| [`05_faces_tools.py`](05_faces_tools.py) | `project_face`: listing supported faces, projecting a corpus file into the Berlin Group shape with its loss report, and returning a refusal as data |

The examples import directly from `pain001_mcp.server`, so install this
package (and the core `pain001` library it depends on) first:

```sh
pip install pain001-mcp   # Python 3.11+
```
