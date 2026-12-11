<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

<p align="center">
  <img src="https://cloudcdn.pro/pain001-mcp/v1/logos/pain001-mcp.svg" alt="pain001-mcp logo" width="128" />
</p>

<h1 align="center">pain001-mcp</h1>

<p align="center">
  Expose pain001 ISO 20022 payment validation, generation and inspection as 24 typed MCP tools.
</p>

<p align="center">
  <a href="https://github.com/sebastienrousseau/pain001-mcp/actions"><img src="https://img.shields.io/github/actions/workflow/status/sebastienrousseau/pain001-mcp/ci.yml?style=for-the-badge&logo=github" alt="Build" height="28" /></a>
  <a href="https://pypi.org/project/pain001-mcp/"><img src="https://img.shields.io/pypi/v/pain001-mcp?style=for-the-badge&color=fc8d62&logo=python" alt="Registry" height="28" /></a>
  <a href="https://sebastienrousseau.com/pain001-mcp/"><img src="https://img.shields.io/badge/docs-manual-blue?style=for-the-badge&labelColor=555555&logo=readthedocs" alt="Docs" height="28" /></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/sebastienrousseau/pain001-mcp"><img src="https://img.shields.io/ossf-scorecard/github.com/sebastienrousseau/pain001-mcp?style=for-the-badge&label=OpenSSF%20Scorecard&logo=openssf" alt="OpenSSF Scorecard" height="28" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0%20OR%20MIT-blue.svg?style=for-the-badge" alt="License: Apache-2.0 OR MIT" height="28" /></a>
  <a href="https://github.com/sebastienrousseau/pain001-mcp/blob/main/docs/POLICIES.md"><img src="https://img.shields.io/badge/Python-3.11%2B-93450a.svg?style=for-the-badge&logo=python" alt="Python 3.11 or newer" height="28" /></a>
  <a href="https://glama.ai/mcp/servers/sebastienrousseau/pain001-mcp"><img src="https://glama.ai/mcp/servers/sebastienrousseau/pain001-mcp/badges/score.svg" alt="Glama MCP server score" height="28" /></a>
</p>

<p align="center">
  <img src="https://cloudcdn.pro/pain001-mcp/v1/images/demo-0.0.98.gif" alt="pain001-mcp CLI help, 24 MCP tools listing, and execution workflow" width="100%" />
</p>

---

## Contents

**Getting started**

- [Install](#install): PyPI, container, staged Unix install and distro recipes
- [Requirements](#requirements): toolchain floor, platforms
- [Quick Start](#quick-start): inspect CLI options and launch the stdio MCP server

**The pain001-mcp ecosystem**

- [The pain001-mcp ecosystem](#the-pain001-mcp-ecosystem): core, MCP, LSP, loaders, mockbank, scaffold, native extension, website and five typed SDKs

**Library reference**

- [Capabilities at a glance](#capabilities-at-a-glance): the current surface by theme
- [Ecosystem comparison](#ecosystem-comparison): short matrix; full table at [`docs/COMPARISON.md`](docs/COMPARISON.md)
- [Benchmarks](#benchmarks): headline numbers; full table at [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md)
- [Features](#features): module-level capability list
- [Configuration](#configuration): core options
- [Examples](#examples): runnable example index

**Operational**

- [When not to use pain001-mcp](#when-not-to-use-pain001-mcp): limitations
- [Development](#development): make targets, fuzzing, CI
- [Security](#security): guarantees and compliance
- [Documentation](#documentation): all reference docs
- [Stability guarantees](#stability-guarantees): SemVer axis, output stability, minimum toolchain discipline
- [License](#license)

---

## Install

### As a Python library

```bash
python -m pip install pain001-mcp
```

> **Latest release: v0.0.98**: released in lockstep with the pain001 suite.
> Requires `pain001 >= 0.0.98` and `pain001-loader-mt101 >= 0.0.98` at suite
> publication (compatibility floor `>= 0.0.97` during staged branch CI) and
> exposes 24 typed MCP tools (see [`DEPRECATIONS.md`](DEPRECATIONS.md)).

Stage the CLI launcher, generated manpage and shell completions with `GNUmakefile`:

```bash
make DESTDIR=/tmp/stage PREFIX=/usr/local install
```

Container images publish to `ghcr.io/sebastienrousseau/pain001-mcp:0.0.98`, and
distro recipes (`deb`, `rpm`, `brew`, `nix`, `aur`) live under [`pkg/`](pkg/).
Standalone static binaries (`musl`) do not apply because `pain001-mcp` is a
pure-Python entry point; Repology tracking applies once two or more
distributions index the package (see [`docs/packaging.md`](docs/packaging.md)).

---

## Requirements

Python 3.11 or newer. See [toolchain policy](docs/POLICIES.md) for the minimum
toolchain floor and compatibility rules; no distro-system-Python claim is made.

| Axis | Policy |
| :--- | :--- |
| Minimum toolchain | Python 3.11+ (`>=3.11,<4.0`) |
| CI matrix | Python 3.11, 3.12, 3.13 and 3.14 on Linux and macOS |
| Floor raises | Coordinated minor-floor review with `pain001` core |

---

## Quick Start

```bash
pain001-mcp --help
pain001-mcp
```

The second command starts the stdio MCP server and waits for a client.
Configure your client to launch `pain001-mcp`. Use `--transport streamable-http`
or `--transport sse` for optional HTTP listeners; secure network access before
exposing any listener beyond loopback.

---

## The pain001-mcp ecosystem

Every repository in the family follows one coordinated suite version and
publishes through its own channels. `pain001-mcp` delegates payment generation,
XSD checks and scheme validation directly to `pain001` core so CLI, REST and
MCP tools return one verdict per payload.

| Component | Purpose | Use case |
| :--- | :--- | :--- |
| [pain001](https://github.com/sebastienrousseau/pain001) | Generation, validation, CLI and REST | Payment-file pipelines |
| **[pain001-mcp](https://github.com/sebastienrousseau/pain001-mcp)** | Model Context Protocol server | Agent tools for payment data |
| [pain001-lsp](https://github.com/sebastienrousseau/pain001-lsp) | Language Server Protocol server | Editor diagnostics for payment data |
| [pain001-loader-mt101](https://github.com/sebastienrousseau/pain001-loader-mt101) | SWIFT MT101 loader plugin | Convert supported MT101 inputs |
| [pain001-loader-xlsx](https://github.com/sebastienrousseau/pain001-loader-xlsx) | Excel loader plugin | Read .xlsx and .xlsm payment inputs |
| [pain001-mockbank](https://github.com/sebastienrousseau/pain001-mockbank) | Synthetic SFTP bank-response test service | Generate pain.002 replies in integration tests |
| [pain001-plugin-template](https://github.com/sebastienrousseau/pain001-plugin-template) | Cookiecutter plugin scaffold | Develop an external loader or validator |
| [pain001-fast](https://github.com/sebastienrousseau/pain001-fast) | Experimental native validation extension | Optional IBAN, BIC and character-set helpers |
| [pain001.com](https://github.com/sebastienrousseau/pain001.github.io) | Website and browser demo | Browse documentation and try the library |
| [pain001-sdk-go](https://github.com/sebastienrousseau/pain001-sdk-go) | Go client for the REST API, tested with the conformance kit | Call the REST API from Go services |
| [pain001-sdk-java](https://github.com/sebastienrousseau/pain001-sdk-java) | Java client for the REST API, tested with the conformance kit | Call the REST API from JVM applications |
| [pain001-sdk-rust](https://github.com/sebastienrousseau/pain001-sdk-rust) | Rust client for the REST API, tested with the conformance kit | Call the REST API from Rust programs |
| [pain001-sdk-dotnet](https://github.com/sebastienrousseau/pain001-sdk-dotnet) | .NET client for the REST API, tested with the conformance kit | Call the REST API from .NET applications |
| [pain001-sdk-cpp](https://github.com/sebastienrousseau/pain001-sdk-cpp) | C++ client for the REST API, tested with the conformance kit | Call the REST API from C++ programs |

---

## Capabilities at a glance

| Area | Capability | Status |
| :--- | :--- | :--- |
| XML generation | `generate_message`, `generate_message_async` and `generate_message_from_file` across `pain.001.001.03` to `.13` and `pain.008.001.02` / `.08` | Bundled XSD validation on every generated message |
| Dry-run and XSD validation | `validate_records`, `validate_xml_against_schema`, `check_payment_file` and `simulate_payment_batch` | Pre-flight record, XSD, message-rule and batch checks |
| Schema and corpus inspection | `list_message_types`, `list_supported_formats`, `get_input_schema`, `list_corpus_files` and `get_corpus_file` | JSON Schema, required fields, CSV columns and golden corpus with provenance |
| Scheme profiles and identifiers | `validate_payment_scheme` (29 rulebook profiles) and `validate_identifier` (IBAN mod-97, BIC ISO 9362) | Scheme-profile checks and structural identifier verification |
| Bank replies and target faces | `parse_pain002`, `parse_camt053` and `project_face` (UK Open Banking, Berlin Group, ISO 2018) | Status and statement parsing plus JSON face projection with loss report |
| MT101 migration and charset | `convert_mt101`, `migrate_records`, `sanitize_to_iso20022_charset` and `suggest_record_fix` | SWIFT MT101 translation, schema migration and review-only non-financial fixes |
| Staging, safety and transports | `stage_payment_batch`, `simulate_clearing` and `commit_payment_batch` over stdio, Streamable HTTP and SSE | Confined writes, structured error payloads without stack traces, no unconfirmed commits |

---

## Ecosystem comparison

This matrix describes the repository's scope, not an independently benchmarked
comparison with competitors.

| Project | Generate payment XML | Real settlement | Synthetic bank replies |
| :--- | :---: | :---: | :---: |
| **pain001-mcp** | Delegates to core | No | Not a bank service |

See [`docs/COMPARISON.md`](docs/COMPARISON.md) for the evidence and complete matrix.

---

## Benchmarks

CI smoke-runs benchmarks. No hardware-independent throughput or latency promise
is made; use the generated run report for measurements.

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| Adapter operations | Run-specific | Python, hardware and dependency versions recorded per run |

See [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md) for methodology and full results.

---

## Features

- Expose 24 typed MCP tools, 1 schema resource (`pain001://schema/{message_type}`)
  and 1 guided prompt (`build_payment_batch`); see the generated
  [tool catalogue](docs/tools.md) for every request and output schema.
- Generate XSD-validated ISO 20022 payment XML in memory, off the asyncio event
  loop or from on-disk CSV, SQLite, JSON, JSONL and Parquet inputs across
  `pain.001.001.03` to `.13` and `pain.008.001.02` / `.08`.
- Pre-flight flat payment records and existing XML files with `validate_records`,
  `validate_xml_against_schema`, `check_payment_file` and
  `simulate_payment_batch` using the same validation ladder as the `pain001`
  CLI and REST API.
- Check structural financial identifiers (`validate_identifier` for mod-97 IBANs
  and ISO 9362 BICs) and compose 29 scheme rulebook profiles
  (`validate_payment_scheme`, including SEPA SCT/SDD/INST/B2B, UK Bacs/FPS/CHAPS,
  US ACH/RTP/wire, CBPR+ and `anti-duplicate`).
- Inspect input contracts (`get_input_schema` for JSON Schema, required fields
  and CSV columns) and browse the validated golden corpus with XSD coverage and
  provenance sidecars (`list_corpus_files`, `get_corpus_file`).
- Parse `pain.002` payment-status reports (`parse_pain002`) and `camt.053` bank
  statements (`parse_camt053`) with workspace path-traversal confinement, and
  project `pain.001` XML into UK Open Banking, Berlin Group NextGenPSD2 or ISO
  2018 JSON with explicit field-loss reports (`project_face`).
- Translate legacy SWIFT MT101 messages into `pain.001`-ready records
  (`convert_mt101`), migrate records across `pain.001` editions
  (`migrate_records`), sanitise text to SWIFT X/Z character sets
  (`sanitize_to_iso20022_charset`), and suggest deterministic review-only fixes
  that refuse financial fields (`suggest_record_fix`).
- Gate disk writes behind dual-control staging (`stage_payment_batch`,
  `simulate_clearing`, `commit_payment_batch`) confined to
  `PAIN001_MCP_OUTPUT_DIR`, serve over `stdio` (default), `streamable-http` or
  `sse`, and export lazy adapters in `pain001_mcp.adapters` for LangChain,
  CrewAI and LlamaIndex without adding mandatory dependencies.

---

## Configuration

Run `pain001-mcp --help` for `--transport` (`stdio`, `streamable-http`, `sse`),
`--host` (default `127.0.0.1`) and `--port` (default `8000`) options.
Set `PAIN001_MCP_OUTPUT_DIR` to confine `commit_payment_batch` XML writes to a
dedicated directory. See the [tool catalogue](docs/tools.md) for tool-level
parameters rather than a hand-copied schema list.

---

## Examples

Run the self-checking scripts under [examples/](https://github.com/sebastienrousseau/pain001-mcp/tree/main/examples). Tests cover valid
and malformed inputs and integration with the core contract.

---

## When not to use pain001-mcp

- Not a bank, clearing house, settlement engine or autonomous payment approver;
  XSD validity and scheme-profile checks do not guarantee bank acceptance or
  regulatory compliance. Validate against your bank's authorised usage
  guidelines before live submission.
- No EBICS, AS2, SWIFT network connectivity or SFTP transport is provided in
  `pain001-mcp`; explicit SFTP delivery lives in the core `pain001[upload]`
  extra.
- `suggest_record_fix` proposes review-only changes to non-financial fields and
  refuses IBANs, BICs, amounts and currencies rather than guessing them.
- `simulate_clearing` models clearing cut-offs and illustrative fee schedules
  for pre-flight review, not real bank settlement or live BIC directory routing.
- Optional HTTP transports (`streamable-http` and `sse`) bind `127.0.0.1`
  without built-in TLS or authentication; place them behind an authenticated
  gateway before binding a non-loopback address.
- Development-branch changes are not published releases; consult
  [migration notes](docs/MIGRATION.md) when upgrading across tool-surface
  consolidations.

---

## Development

```bash
poetry install
poetry run make check
poetry run make security
poetry run python scripts/tool_catalogue.py --check
poetry run python scripts/render_readme.py --check
```

Coverage is gated at 100% line and branch. See [CONTRIBUTING.md](CONTRIBUTING.md)
and [DEVELOPMENT.md](DEVELOPMENT.md). README is generated from the canonical
layout and `docs/readme-values.json`; CI rejects drift.

---

## Security

Treat requests as untrusted. Protect HTTP listeners and avoid real secrets in
logs. File writes stay confined to `PAIN001_MCP_OUTPUT_DIR` and corrections never
patch IBANs, BICs, amounts or currencies. Text-taking tools are fuzzed with
Atheris and ClusterFuzzLite, and the committed seed corpus replays on every push.

Report vulnerabilities according to [`SECURITY.md`](SECURITY.md).

---

## Documentation

Latest release: `v0.0.98` (requires `pain001 >= 0.0.98` and `pain001-loader-mt101 >= 0.0.98` at coordinated suite publication; branch floor `>= 0.0.97` during staged rollout).

[What is pain.001?](https://pain001.com/pain-001/) · [User manual](https://sebastienrousseau.com/pain001-mcp/) · [API reference](https://sebastienrousseau.com/pain001-mcp/api.html) ·
[Tool catalogue](docs/tools.md) · [Developer guide](DEVELOPMENT.md) · [Architecture](ARCHITECTURE.md) ·
[Migration guide](docs/MIGRATION.md) · [Deprecations](DEPRECATIONS.md) · [Packaging notes](docs/packaging.md) ·
[Implementation plan](https://github.com/sebastienrousseau/pain001/blob/main/docs/IMPLEMENTATION-PLAN.md) ·
[Ecosystem map](#the-pain001-mcp-ecosystem)

---

## Stability guarantees

Versions advance in coordinated `0.0.1` steps with core. The maintainer opens
releases; this iteration ships 0.0.98 with the family. Public API and tool
contract changes are gated by `make api` and recorded in
[`DEPRECATIONS.md`](DEPRECATIONS.md). No stronger platform or stability
guarantee is implied.

---

## License

Dual-licensed under [Apache-2.0](LICENSES/Apache-2.0.txt) OR [MIT](LICENSES/MIT.txt), at your
option. See [LICENSE](LICENSE). Dependencies retain their own licences.

Copyright &copy; 2026 <a href="https://sebastienrousseau.com/" rel="author">Sebastien Rousseau</a>.

<!-- mcp-name: io.github.sebastienrousseau/pain001-mcp -->
