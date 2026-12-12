<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- Restore multi-sentence behavioural semantics, error-return guarantees, and
  explicit sibling-tool disambiguation across all 24 registered MCP tool lead
  descriptions (and regenerated `docs/tools.md`) while keeping every tool
  within `passmcp`'s 500-token per-tool and 10,000-token total catalogue
  budgets, lifting Glama TDQS tool-definition quality back to Grade A.

## [0.0.98] - 2026-12-11

### Changed

- Upgrade `README.md` (via `docs/readme-template.md` and
  `docs/readme-values.json`) to full portfolio and MCP Server Standard
  compliance: serve the dedicated `pain001-mcp.svg` logo and
  `demo-0.0.98.gif` from `cloudcdn.pro`, align the seven-badge header
  (including the manual root URL and Glama score badge), list all 14
  repositories in the `pain001` ecosystem table, expand `Capabilities at a
  glance` to seven rows covering all 24 MCP tools, expand `Features` and
  `When not to use pain001-mcp`, and append the canonical copyright notice
  above the MCP Registry marker.
- Synchronize release metadata to `0.0.98` across `pyproject.toml`,
  `pain001_mcp/__init__.py`, `CITATION.cff`, `glama.json`, `server.json`,
  `pkg/` packaging recipes, `.github/ISSUE_TEMPLATE/bug_report.yml`, and
  `releases/v0.0.98.md`, retaining `pain001 >= 0.0.97` and
  `pain001-loader-mt101 >= 0.0.97` compatibility floors until lockstep
  suite publication.

### Fixed

- Remove unpinned `pip3 install --no-deps` from `.clusterfuzzlite/build.sh`
  in favour of `PYTHONPATH` plus `compile_python_fuzzer --paths` after
  hash-pinned `requirements/runtime.txt` installation (OpenSSF Scorecard
  `Pinned-Dependencies`).
- Remove unused `_SCHEME_PROFILE_LIST` module constant in
  `pain001_mcp/_common.py` (CodeQL `py/unused-global-variable`).
- Declare handshake fallback revisions (`2025-11-25` through `2024-11-05`) in
  `server/discover` `supportedVersions` over Streamable HTTP while keeping
  `stdio` discovery stateless-only, and serve SEP-2164 missing-resource
  `-32602` replies (`error.data.uri`) with HTTP `200` in
  `pain001_mcp/_mcp_compat.py` (`passmcp` `protocol.deprecated_features` and
  `protocol.unknown_resource`).

## [0.0.97] - 2026-12-11

### Added

- Tier `L3` compliance declaration in `.compliance.yml` (`criticality: standard`,
  `owner: sebastienrousseau`) and ADR 0005 (`docs/adr/0005-consolidate-mcp-tools-under-twenty-five.md`).
- `DEPRECATIONS.md` and `docs/MIGRATION.md` mapping the six folded read-only
  tools from `0.0.96` to their parameterised `0.0.97` replacements.
- `GNUmakefile` implementing the Unix `PREFIX`/`DESTDIR` `install` and
  `uninstall` contract, backed by `scripts/gen_cli_docs.py` (`make man`,
  `make completions`) generating `build/man/pain001-mcp.1` and `bash`, `zsh`
  and `fish` completions from the `argparse` CLI definition.
- `pkg/` packaging recipes (`deb`, `rpm`, `brew`, `nix`, `aur`, `VERIFY.md`)
  and `docs/packaging.md` for distribution maintainers, plus reproducible
  wheel/sdist verification (`scripts/check_reproducible.py`, `make reproducible`).
- ClusterFuzzLite configuration (`.clusterfuzzlite/Dockerfile`,
  `.clusterfuzzlite/build.sh`, `.clusterfuzzlite/project.yaml`), pull-request
  workflow (`.github/workflows/cflite-pr.yml`), and deterministic seed-corpus
  replay (`fuzz/corpus/`, `scripts/replay_fuzz_corpus.py`).
- Standard-library AST public-API breakage gate (`scripts/check_api.py`,
  `scripts/api_baseline.json`, `make api`), locked dependency-count baseline
  gate (`dependency-baseline.json`, `scripts/check_dependencies.py`), and
  offline link and built-HTML author-footer checks (`scripts/check_links.py`,
  `make linkcheck`).
- OS x Python CI test matrix (`ubuntu-latest` and `macos-latest`), staged
  install and README Quick Start CI smoke job, and `.devcontainer/` Docker
  build smoke job in `.github/workflows/ci.yml`.

### Changed

- Consolidate the registered MCP surface from 30 tools to 24 tools per
  `MCP-SERVER-STANDARD.md` section 4 (`<= 25` tools):
  - `get_required_fields` and `inspect_template` fold into
    `get_input_schema(message_type, section="schema" | "required" | "columns")`.
  - `get_corpus_provenance` folds into
    `get_corpus_file(scenario_id, version, variant, detail="xml" | "provenance" | "both")`.
  - `get_corpus_coverage` folds into
    `list_corpus_files(kind, country, version, include_coverage=True)`.
  - `list_faces` folds into `project_face()` when called with `xml_content`
    and `face` omitted.
  - `list_scheme_profiles` folds into `validate_payment_scheme()` when called
    with `records` omitted.
- Update `README.md` (via `docs/readme-template.md` and
  `docs/readme-values.json`) to serve the demo GIF from
  `https://cloudcdn.pro/pain001-mcp/v1/images/demo-0.0.97.gif`, add the
  minimum-toolchain policy table, link the family implementation plan, and
  document Repology and static-binary applicability.
- Replace `.github/pull_request_template.md` with the canonical portfolio
  template.

## [0.0.96] - 2026-12-08

### Changed

- Release 0.0.96 in lockstep with the pain001 suite. The 30 MCP tools
  behave as they did in 0.0.95; the package code is unchanged beyond
  the version.
- Requires pain001 0.0.96 and pain001-loader-mt101 0.0.96. Suite
  Consistency pins the core's ecosystem check at `54a865e`, the
  pain001 0.0.96 release.
- `poetry.lock` and the hash-pinned sets move the two suite packages
  to 0.0.96 and lxml to 6.2.1, the floor core 0.0.96's `fast` extra
  requires. Dependabot #199 to #206 are folded in: cryptography
  51.0.1 (with cffi 2.1.1), fastapi 0.165.2, opentelemetry-api
  1.46.1 and mutmut 3.10.0 raise their floors in `pyproject.toml`;
  filelock 4.3.3, virtualenv 21.16.0 and soupsieve 4.1.4 raise theirs
  in `requirements/*.in`; docs-lint and mcp-inspect take
  actions/setup-node 7.2.0.
- The shared suite conformance file is split by theme into
  `tests/test_suite_conformance.py` (versioning, the coverage gate, the
  Python floor) and `tests/test_suite_conformance_tooling.py` (shipped
  files, toolchain, CI), each within the 500-line file ceiling and each
  with its own canonical stamp. Every assertion is unchanged;
  `_dev_spec` is split into helpers to bring it under the complexity
  ceilings, and a new check fails if either file goes missing.
- `tests/test_suite_conformance.py` and
  `tests/test_suite_conformance_tooling.py` take the current canonical
  copies from code-portfolio-compliance (`suite_conformance/`, rolled
  out with `tools/suite_rollout.py`): their docstrings and the
  self-check's failure message now say where to change them. No
  assertion changes. `DEVELOPMENT.md` now say the same, and no longer
  describe one file from one canonical set.

## [0.0.95] - 2026-12-06

### Changed

- Release 0.0.95 in lockstep with the pain001 suite. The 30 MCP tools
  behave as they did in 0.0.94; nothing else changed in this
  repository beyond the version.
- Requires pain001 0.0.95 and pain001-loader-mt101 0.0.95;
  `poetry.lock` and the hash-pinned runtime, ci, docs and fuzz sets
  move those two packages to 0.0.95, and nothing else moves. Suite
  Consistency pins the core's ecosystem check at `0926936`, the
  pain001 0.0.95 release.

## [0.0.94] - 2026-12-05

### Changed

- Release 0.0.94 in lockstep with the pain001 suite. The 30 MCP tools
  behave as they did in 0.0.93; nothing else changed in this
  repository beyond the version.
- Requires pain001 0.0.94 and pain001-loader-mt101 0.0.94;
  `poetry.lock` and the hash-pinned runtime, ci, docs and fuzz sets
  move those two packages to 0.0.94, and nothing else moves. Suite
  Consistency pins the core's ecosystem check at `ab0d84c`, the
  pain001 0.0.94 release.

## [0.0.93] - 2026-12-04

### Changed

- Release 0.0.93 in lockstep with the pain001 suite.
- Requires pain001 0.0.93 and pain001-loader-mt101 0.0.93;
  `poetry.lock` and the hash-pinned runtime, ci, docs and fuzz sets
  move those two packages to 0.0.93, and nothing else moves. Suite
  Consistency pins the core's ecosystem check at `8d2058a`, the
  pain001 0.0.93 release.
- SPDX headers, `CITATION.cff` and the package authors field name the
  maintainer's GitHub noreply address instead of a personal one, as
  the core does. `KEYS.asc` is unchanged, so existing signed tags
  still verify. `tests/test_suite_conformance.py` is the core's new
  canonical copy, whose SPDX line changed the same way.

## [0.0.92] - 2026-12-03

### Changed

- `KEYS.asc` trusts a third maintainer signing key,
  `SHA256:YW6A305mrqvkDIkp1SY4E3K3kUlgnQx3vm3pSoYfu/0`
  (ECDSA P-256, held in Secretive on rousseau-mb-neo), which signs
  this release's commits and tag, so `git verify-tag` against
  `KEYS.asc` succeeds for them.
- Release 0.0.92 in lockstep with the pain001 suite.
- Requires pain001 0.0.92 and pain001-loader-mt101 0.0.92;
  `poetry.lock` and the hash-pinned runtime, ci, docs and fuzz sets
  move those two packages to 0.0.92 and pyyaml to 6.0.4, the floor
  pain001 0.0.92 declares. Suite Consistency pins the core's
  ecosystem check at `d1fa880`, the pain001 0.0.92 release.
- Development and CI tooling moves forward, folded from Dependabot
  #186 to #190: packaging 26.4 and httpx 0.29.0 (floors raised in
  `pyproject.toml` and `requirements/ci.in`), dulwich 1.2.22 and
  certifi 2026.11.20 (floors raised in `requirements/build.in`; certifi
  and packaging also move in the docs, sbom and fuzz sets), and the
  CodeQL (4.39.5), cosign-installer (4.1.4), sbom-action (0.24.4) and
  check-ecosystem (pain001 0.0.91) action pins. No runtime dependency
  changes.

## [0.0.91] - 2026-11-24

### Changed

- Release 0.0.91 in lockstep with the pain001 suite.
- Requires pain001 0.0.91 and pain001-loader-mt101 0.0.91;
  `poetry.lock` and the hash-pinned runtime, ci, docs and fuzz sets
  move only those two packages.
- Development and CI tooling moves forward, folded from Dependabot
  #178 to #183: ruff 0.17.6 and fastapi 0.165.0 (floors raised in
  `pyproject.toml`), filelock 4.3.1, virtualenv 21.15.13 and soupsieve
  4.1.3 in the hash-pinned `requirements/` sets (floors raised in the
  `.in` files), and the CodeQL, Scorecard (2.6.0) and check-ecosystem
  (pain001 0.0.90) action pins. No runtime dependency changes.

### Security

- `commit_payment_batch` hardening, reported privately by Serhii Shunko
  (confinement itself held on 0.0.90; none of these escapes the output
  directory):
  - an `output_file_path` with a NUL byte raised `ValueError` out of the
    tool instead of returning `{"error": ...}`, after creating its
    parent directories; it is now refused before anything is created;
  - a trailing `/` or `\` (`"dir.xml/"`) wrote a regular file, and
    `"."` wrote a file at the output root itself when the root did not
    exist yet and ended in `.xml`; both are refused;
  - committed files are created owner-only (`0o600` before the umask)
    rather than with the default mode, and a write that fails part way
    removes the partial file;
  - refusal and write-failure messages name the caller's path and the
    reason, no longer the server's resolved output directory.

## [0.0.90] - 2026-11-16

### Changed

- Release 0.0.90 in lockstep with the pain001 suite.
- Requires pain001 0.0.90 and pain001-loader-mt101 0.0.90;
  `poetry.lock` and the hash-pinned runtime, ci, docs and fuzz sets
  move only those two packages.
- The container image runs on `python:3.15-slim` (digest-pinned),
  folded from Dependabot #176. The Python package's supported and
  tested versions are unchanged.

## [0.0.89] - 2026-11-16

### Changed

- Release 0.0.89 in lockstep with the pain001 suite. Requires pain001
  0.0.89 and pain001-loader-mt101 0.0.89; `poetry.lock` and the
  hash-pinned runtime, ci, docs and fuzz sets move those two packages
  and click 8.5.0 to 8.5.1, the floor core 0.0.89 requires. Nothing in
  this server used the core CLI flags 0.0.89 removed.
- Development and CI tooling moves forward, folded from Dependabot
  #170 to #175: ruff 0.17.5 and complexipy 9.0.0 (floors raised in
  `pyproject.toml` and `requirements/ci.in`), codespell 2.4.3,
  myst-parser 5.2.0 (with mdit-py-plugins 0.7.0), filelock 4.2.10 and
  virtualenv 21.15.6 in the hash-pinned `requirements/` sets. No
  runtime dependency changes.

## [0.0.88] - 2026-11-14

### Changed

- Release 0.0.88 in lockstep with the pain001 suite. Requires pain001
  0.0.88 and pain001-loader-mt101 0.0.88; `poetry.lock` and the
  hash-pinned requirement sets move only those two packages.
- Suite Consistency pins the core's ecosystem check at `404ebb9`
  (pain001 v0.0.88), which checks the five SDKs as family members, and
  its job is named "Every family publication agrees" rather than
  counting nine publications.

### Security

- Raise the `opentelemetry-api` floor from `>=1.45.1` to `>=1.45.2`
  across `pyproject.toml`, `requirements/runtime.in`, and the
  hash-pinned `requirements/{runtime,ci,docs,fuzz}.txt` lockfiles,
  clearing `CVE-2026-126360`.

### Fixed

- Remove cross-tool imperative directives (`Do not use`, `call X`)
  from the `list_corpus_files` and `list_message_types` tool docstrings
  so each description governs only its own tool (`passmcp`
  `catalog.text.shadowing`, enforced by
  `tests/test_tool_vocabulary.py`). `passmcp check --stdio` scores the
  server 98.125 / 100 with this change, up from 90.625 on 0.0.87.

## [0.0.87] - 2026-11-12

### Changed

- Release 0.0.87 in lockstep with the pain001 suite.
- **Verdicts change.** `validate_records`, `generate_message`,
  `generate_message_async`, `generate_message_from_file`,
  `simulate_payment_batch` and `stage_payment_batch` now run the core's
  validation ladder (`pain001.validate`, pain001 0.0.87), the one the
  pain001 CLI and REST API run, so every surface gives one verdict for
  one payload. What an MCP client sees:
  - the generators refuse what the CLI refuses, for example
    `currency=EURO` or `eur` (`P001-E030`), where they returned XML;
  - `validate_records` accepts rows whose values are text, as a CSV
    gives them (the core's own sample), where it refused them;
  - each `validate_records` error carries `line` (from 1) and `code`
    (the core's stable `P001-E...` issue code) beside `row`, `path` and
    `message`; a generator's error payload carries an `issues` list of
    `{line, column, code, message}`;
  - the checks run in the CLI's order: a row-contract or identifier
    problem refuses the batch as a whole (`valid_count` 0) and the JSON
    Schema is not reached, so fewer problems may be listed at once;
  - an empty `records` list is an `{"error": ...}`, not a valid batch;
  - records with no `nb_of_txs` or `ctrl_sum` still validate and
    generate: the values the generator computes are filled in first.
- `generate_message_from_file` reads every format the core's loader
  reads (CSV, SQLite, JSON, JSONL, Parquet), as `list_supported_formats`
  already said, through the CLI's own loader; a CSV row with more
  values than columns is refused with `P001-E002` instead of failing.
- Requires pain001 0.0.87 and pain001-loader-mt101 0.0.87.
- Suite Consistency no longer runs on another workflow's completion
  (`workflow_run`). It audits the family daily and on dispatch, as the
  core's does, since that trigger runs with the default branch's trust
  whatever started it. Regenerated from pain001's
  `scripts/render_ecosystem_workflows.py`.

### Fixed

- `generate_message` and its async and file variants generated XML
  for rows the pain001 CLI and REST API refuse (`currency=EURO`), and
  `validate_records` refused the core's own sample CSV rows, because
  the tools ran their own checks: a JSON Schema pass on raw values in
  `validate_records`, none in the generators.
  `tests/test_verdict_parity.py` runs the same fixtures through the
  CLI, the REST API and the MCP tools and checks the verdicts and issue
  codes agree.
- Every Python file states the project's licence, `Apache-2.0 OR MIT`, as
  SPDX headers. The package modules and several tests carried an
  Apache-2.0-only notice, and the examples, scripts, Sphinx config and
  a few tests had none.
- Suite Consistency pins the core's ecosystem check at `febcd0a`, which
  accepts the five pain001 SDK repositories as known members not yet
  released. From the 0.0.86 release until this change every scheduled
  run failed on them as undeclared repositories.
- `ARCHITECTURE.md` no longer says the server only speaks stdio. It
  now describes the optional streamable-HTTP and SSE transports from
  ADR 0004: their paths, the `127.0.0.1:8000` default, and that they
  carry no authentication or TLS of their own.

## [0.0.86] - 2026-11-11

### Added

- Add a code of conduct (adapted from Contributor Covenant 2.1, the
  suite's shared text), a pull request template and a markdownlint CI
  job (`docs-lint.yml`, configured in `.markdownlint-cli2.jsonc`); fix
  the Markdown it flagged, including a doubled blank line in the README
  template.
- Run the README Quick Start commands as tests
  (`tests/test_readme_snippets.py`), so a renamed flag or broken entry
  point fails CI before a reader copies it.
- Spelling gate: a `codespell` job in `docs-lint.yml` (hash-pinned in
  `requirements/docs-lint.txt`, configured in `[tool.codespell]`) and
  the matching pre-commit hook.
- A dev container (`.devcontainer/devcontainer.json`) that installs the
  Poetry environment and finishes with `make check`.
- `KEYS.asc`: the maintainer's SSH signing keys in allowed-signers
  form, the same keys as the core library's; commits and the `v0.0.85`
  tag verify against it.
- `DEVELOPMENT.md` now lists every CI workflow with the local command
  that reproduces it, the test layout and the release model; `make docs`
  and `make docs-linkcheck` build and link-check the manual.
- The manual includes `ARCHITECTURE.md`.
- `GOVERNANCE.md` gains a continuity plan (each asset, who holds it,
  and what is not yet arranged) and states the solo-maintainer review
  setting on `main`.
- `scripts/render_readme.py --check`, already a CI step, also fails
  when the README's headings leave the portfolio template's order or a
  `{{...}}` token is unresolved (`tests/test_render_readme.py`).
- The manual is built with warnings as errors and link-checked on every
  pull request and release-branch push (`docs.yml`), not only when
  `main` deploys it; deployment now runs `actions/configure-pages`. The
  API reference adds the `check_payment_file` tool and the transport and
  command-line modules, and every page's footer links the author.
- `examples/README.md` indexes all five examples in its table, and a
  test fails when a numbered example is missing from it.

### Changed

- Release 0.0.86 in lockstep with the pain001 suite and require core
  pain001 0.0.86 and pain001-loader-mt101 0.0.86; the locks resolve
  their published artifacts.
- The README follows the portfolio template exactly: the extra
  "MCP Registry" section is gone, and the `mcp-name:` marker the
  registry reads moves into a hidden comment under License. The docs
  badge, User manual and API reference link the published manual
  instead of `docs/index.md`, and the demo's alt text says what it
  shows.

### Fixed

- CI ran only the first three examples; `04_corpus_tools.py` and
  `05_faces_tools.py` were never executed there. CI and `make examples`
  now run every numbered example by glob, and examples 01 to 03 check
  their own results and exit non-zero on a wrong one.
- The in-process example test passed pytest's own arguments to
  `03_parse_bank_replies.py`, which parsed `--cov=pain001_mcp` as a
  file path and printed an error payload while the test passed. The
  test now resets `sys.argv` and covers every numbered example.
- The `01_mcp_tools.py` usage line named a file that does not exist.
- `SECURITY.md` said the server only speaks stdio and opens no socket;
  `--transport streamable-http` and `sse` open a loopback HTTP listener
  without authentication, which it now states. It also gains the
  supported-versions policy `SUPPORT.md` pointed to, GitHub private
  vulnerability reporting as the first channel, and the suite's
  response goals (5 working days to acknowledge, in place of a 48-hour
  promise), and names this repository's own Dependabot configuration.
- `CONTRIBUTING.md` stated an Apache-2.0-only licence and showed a
  commit without `-s`, which `dco.yml` rejects; it now states the dual
  licence and signs off.
- Two codes of conduct (`CODE-OF-CONDUCT.md` and `CODE_OF_CONDUCT.md`)
  disagreed; the older one is removed and `GOVERNANCE.md` links the
  other. Markdown files that declared `Apache-2.0` alone, or no SPDX
  identifier, now declare `Apache-2.0 OR MIT`, the package licence;
  `scripts/tool_catalogue.py` writes it into `docs/tools.md`.
- The manual's changelog turned file names such as `ROADMAP.md` into
  links to `http://ROADMAP.md` (MyST fuzzy linkify, now off), and the
  roadmap's link to the tool catalogue did not resolve.

## [0.0.85] - 2026-11-10

### Changed

- Release 0.0.85 in lockstep with the pain001 suite and require core
  pain001 and pain001-loader-mt101 0.0.85; the locks resolve their
  published artifacts.
- Point usage questions at this repository's GitHub issues: SUPPORT.md, SECURITY.md, GOVERNANCE.md, CODEOWNERS and the issue-template contact link no longer send them to GitHub Discussions, which the suite does not use.

### Fixed

- The bug-report form's version placeholders read the current release instead of 0.0.52.

## [0.0.84] - 2026-11-09

### Added

- Audit all nine suite repositories and their publication channels daily and after publishing workflows. The shared read-only checker retains JSON evidence of partial rollouts.

### Changed

- Require core pain001 and pain001-loader-mt101 0.0.84. Finalize locks from their published artifacts before this member releases.


### Fixed

- Include the declared licence files and README in the container build context before package installation.

- Emit the existing Apache-2.0 OR MIT licence as a PEP 639 expression. Remove the erroneous proprietary classifier produced by legacy Poetry metadata.

## [0.0.83] - 2026-11-09

### Fixed

- The release's facts file is attached as
  `pain001-mcp-<version>.facts.json`, as the 0.0.82 notes say and as
  core names its own; 0.0.82 attached it as
  `pain001-mcp-v0.0.82.facts.json`, after the tag. `scripts/facts.py
  --asset` now writes and names the file, and a test holds the
  workflow and the docs to that one name.

### Changed

- Requires `pain001 >= 0.0.83, < 1` and `pain001-loader-mt101 >=
  0.0.83, < 1`, the suite's lockstep floors; `poetry.lock` and the
  hash-pinned runtime, ci, docs and fuzz sets move both to 0.0.83. The
  tools and their results are unchanged: the core's 0.0.83 work is XML
  signing and signature verification, which no tool calls.
- Workflow actions: github/codeql-action, docker/login-action and
  sigstore/cosign-installer 4.1.3 move to their latest pinned commits
  (Dependabot #160).

## [0.0.82] - 2026-11-09

### Added

- `check_payment_file` checks an existing pain.001 or pain.008 file, sent
  as XML text, with the core's `check_document` (pain001 >= 0.0.82): the
  XSD of the message type its namespace names, the message definition's
  cross-element rules, and the scheme profiles and Schematron preset
  asked for, every finding at once. A Schematron rulebook is named by
  preset only, never a path. 30 tools.
- Every release attaches `pain001-mcp-<version>.facts.json` (version,
  Python and pain001 floors, the tools, resource templates and prompts an
  MCP client lists, and their counts), generated by `scripts/facts.py`; a
  test holds `glama.json` and `docs/tools.md` to the real tool count.

### Changed

- Requires `pain001 >= 0.0.82, < 1`, the release that ships
  `check_document`; `poetry.lock` and the hash-pinned ci, docs, fuzz and
  runtime sets move pain001 from 0.0.81 to 0.0.82.
- Requires `pain001-loader-mt101 >= 0.0.82, < 1`; the same locks move
  it from 0.0.81 to 0.0.82.
- Dependencies: anyio 4.16.0, dulwich 1.2.21, filelock 4.2.9, ruff
  0.17.4 and virtualenv 21.15.5 (Dependabot #154 to #158), in
  `poetry.lock` and every requirements lock that pins them.

## [0.0.81] - 2026-11-08

### Added

- `list_scheme_profiles` lists every scheme profile the core ships, in
  name order, so an agent can choose one before calling
  `validate_payment_scheme`: its name, the description `pain001 plugins
  list` shows, the prefix of the rule ids a rail profile reports, and the
  public documents a rail or purpose mandate was built from. All of it
  comes from the installed pain001. 29 tools.
- `validate_records`, `generate_message` and `generate_message_async`
  take `identifier_checks` (default true), the CLI's
  `--no-identifier-checks`.

### Fixed

- The tools that take inline rows give the CLI's answer. pain001 0.0.81
  checks every IBAN (mod-97) and BIC (ISO 9362) column and refuses rows
  that would not share one PmtInf, but only on its loaders, which these
  tools never call: an IBAN with a broken check digit validated and
  generated here while the CLI refused it, and a batch that generation
  refuses passed `validate_records`. Now `validate_records` reports each
  bad identifier as a row error naming the column (never the value) and
  refuses a mixed batch with the generator's message, and
  `generate_message`, `generate_message_async` and
  `generate_message_from_file` refuse a bad identifier with the core's
  message. `simulate_payment_batch` and `stage_payment_batch` inherit
  both checks, so a batch with more than one debtor, execution date or
  charge bearer is refused there too.

### Changed

- Requires pain001 and pain001-loader-mt101 0.0.81, in lockstep
  (`pyproject.toml` and `requirements/runtime.in`). `poetry.lock` and
  the hash-pinned requirements pin both at 0.0.81.
- The scheme parameters (`validate_payment_scheme.profile`, and
  `scheme` on `simulate_payment_batch` and `stage_payment_batch`) carry
  the core's `PROFILES` as a JSON Schema `enum`, beside a `pattern` for a
  comma-separated list of them, so a client sees the valid names without
  reading the description. The schema accepts exactly the specs the
  core's `validate_scheme` accepts; the core still checks the value.
- `list_message_types` takes each name from the core's
  `TemplateMetadata.display_name` (for example "Customer Credit Transfer
  Initiation V09"); the name table restated in this server is gone.
- `server.py` is split into one module per tool family (`_catalogue`,
  `_records`, `_generate`, `_replies`, `_schemes`, `_corpus`, `_staging`,
  `_clearing`, with `_common` and `_shapes`); `server.py` registers and
  re-exports every tool. Tool names, schemas and results are unchanged,
  and every function is now within the complexity ceilings, so the
  complexity baseline no longer lists any of them.

## [0.0.80] - 2026-11-07

### Security

- `commit_payment_batch` writes only inside its output directory
  (GHSA-hqw7-q8v2-pq3m). It used to write the XML to any path the caller
  named, creating parent directories and replacing existing files, so an
  agent driven by untrusted content, or any client reaching the HTTP or
  SSE transports, could create or overwrite files anywhere the server's
  user can write. Writes now go to `PAIN001_MCP_OUTPUT_DIR`, else the
  server's working directory: a path outside it (symlinks resolved) is
  refused, only `.xml` files are written, and an existing file is never
  replaced. `output_file_path` in the result is the resolved path.
  Affected: 0.0.72 to 0.0.79.
- The staging and commit tools no longer call themselves dual control:
  the confirmation token goes back to whoever staged the batch, so it
  prevents a commit by accident, not by the same caller.

### Changed

- Requires pain001 and pain001-loader-mt101 0.0.80, in lockstep.

## [0.0.79] - 2026-11-07

The pain001 family's 0.0.79 release, on the pain001 0.0.79 floor.

### Changed

- Requires `pain001[fast] >= 0.0.79, < 1` and
  `pain001-loader-mt101 >= 0.0.79, < 1` (`pyproject.toml` and
  `requirements/runtime.in`). pain001 0.0.79 returns every transaction
  from `parse_pain002` and every statement from `parse_camt053`, and
  reads the camt.053.001.08 entry status.
- The `profile` and `scheme` parameters of `validate_payment_scheme`,
  `simulate_payment_batch` and `stage_payment_batch` list every scheme
  profile the installed pain001 ships, built from
  `pain001.validation.schemes.PROFILES` at import, and say that several
  can be joined by commas. `validate_payment_scheme` listed 4 of the
  core's 29.
- The release page is written by the release workflow in the suite's
  shape. A last `release-notes` job, once the SBOMs are attached, runs
  `scripts/release_notes.py publish`: the title is `pain001-mcp X.Y.Z`,
  the Highlights come from `releases/vX.Y.Z.md`, What's Changed lists
  the pull requests merged since the previous release, and Checksums
  gives the SHA-256 of every asset. The 0.0.77 and 0.0.78 pages had to
  be rewritten by hand.
- Release notes live in `releases/vX.Y.Z.md`, starting with
  `releases/v0.0.78.md` (the published 0.0.78 Highlights).
  `tests/test_release_notes.py` fails a pull request whose CHANGELOG
  dates the version while that note is missing or has other than 2 to
  4 highlights. Both files are vendored byte-identical from `pain001`.
- The README states the latest release, as the other suite members'
  do.

### Fixed

- `stage_payment_batch` suggested the scheme profiles `sepa-instant`,
  `bacs` and `cbpr-plus`, which do not exist; an agent that copied one
  got "Unknown scheme profile". The real names are `sepa-inst`,
  `uk-bacs` and `cbpr-cross-border`. A test now fails when a tool
  description or schema quotes a profile the core does not have.
- `list_message_types` returned the raw type as the name of
  `pain.001.001.13` and `pain.008.001.08`; both now have their human
  names, and a test fails when a core message type has none.
- `parse_camt053` declared no `statements` field, so the structured
  result dropped every statement after the first that pain001 0.0.79
  returns.
- The README linked the licence texts to `LICENSE-APACHE` and
  `LICENSE-MIT`, which do not exist; it now links `LICENSES/`.
  ROADMAP.md still called 0.0.52 the current release, and the Glama
  description named only the SEPA and cross-border rulebooks.
- The README still called the faces tools unreleased and said no PyPI
  release was part of the work; both shipped in 0.0.78.
- RELEASING.md said the GitHub release body came from the CHANGELOG;
  the publish job used `--generate-notes`.

## [0.0.78] - 2026-11-07

The pain001 family's 0.0.78 release, on the pain001 0.0.78 floor,
which adds faces.

### Added

- Faces (pain001 >= 0.0.78): `list_faces` names each face, its target
  and the binding keys it accepts; `project_face` takes a pain.001
  document as XML text and returns the payload for UK Open Banking
  v4.0.1, Berlin Group NextGenPSD2 v1.3.16 or ISO 20022 element names,
  with a loss report of every source element not carried. A refusal
  (an element the target requires is missing, a binding the face does
  not accept, a file path instead of XML, an entity declaration) is an
  `{"error": ...}` payload. With an older pain001 both tools say which
  version they need. The server registers 28 tools.
- `examples/05_faces_tools.py`, run by `make examples`.

### Changed

- Requires `pain001[fast] >= 0.0.78, < 1` and
  `pain001-loader-mt101 >= 0.0.78, < 1` (`pyproject.toml` and
  `requirements/runtime.in`).

### Fixed

- The README called `suggest_record_fix` unreleased; it shipped in
  0.0.77.

## [0.0.77] - 2026-11-06

The pain001 family's 0.0.77 release, on the pain001 0.0.77 floor.
0.0.76 was prepared on 2026-11-05 (#148) but never merged, tagged or
published, so its changes ship here.

### Security

- The build tree takes dulwich 1.2.20 and virtualenv 21.15.1.

### Changed

- Requires `pain001[fast] >= 0.0.77, < 1` and
  `pain001-loader-mt101 >= 0.0.77, < 1` (`pyproject.toml` and
  `requirements/runtime.in`).
- opentelemetry-api 1.45.2 and certifi 2026.10.23; development tools
  ruff 0.17.3, pytest 9.2.0, pytest-benchmark 5.3.1, mypy 2.4.1,
  complexipy 8.3.0 and mutmut 3.8.1. Every requirement file is
  regenerated with the command in its header.
- CI: one stable required check per versioned matrix.

### Fixed

- `glama.json` described 21 tools and a corpus of 42 scenarios; the
  server registers 26 tools and the corpus holds 43 scenarios.

## [0.0.75] - 2026-10-27

The pain001 family's 0.0.75 release, on the pain001 0.0.75 floor, and
the first on Python 3.11 or newer.

### Security

- The release build tooling (`requirements/build.txt`) floors
  `filelock >= 4.2.1` (GHSA-9vhv-jxww-xfm5, GHSA-567q-5qvw-pf92,
  GHSA-v4x8-3wr5-3wq8; it pinned 4.0.10) and `virtualenv >= 21.14.13`
  (GHSA-cx6f-vjhg-g3cc; it pinned 21.14.11). filelock 4.2.1 needs
  Python 3.11, so the tree is compiled for 3.12, the Python of every job
  that installs it.
- The CI tree (`requirements/ci.txt`) pinned filelock 4.1.0 on Python
  3.10, for which no fixed filelock exists. With the 3.11 floor (below)
  pip-audit, which pulls it in, installs on every supported Python with
  `filelock >= 4.2.1`.
- The same tree floors `dulwich >= 1.2.19` (it pinned 1.2.17), in place
  of Dependabot #130, whose recompile dropped the platform markers.
- The release SBOMs (CycloneDX and the pip-licenses manifest) describe
  the locked runtime environment. The SBOM tools are installed outside
  Poetry's venv, so `poetry run` pointed them at their own interpreter
  and the SBOM listed the tooling, not the runtime set; both now take
  the venv's interpreter explicitly.
- The MCP Inspector conformance job pins `@modelcontextprotocol/inspector`
  to 2.10.1, so a new npm publish cannot change what CI runs.
- The MCP Registry publish job installs `mcp-publisher` v1.8.1 and
  checks its SHA-256 before running it; it fetched whatever
  `releases/latest` pointed at and piped it straight into `tar`.

### Fixed

- The GitHub release that `release.yml` creates is titled
  `pain001-mcp X.Y.Z`, as the suite's release invariants require. It was
  titled with the bare tag (`v0.0.74`) and corrected by hand afterwards.

### Removed

- Python 3.10 support. The floor is 3.11 (`python = ">=3.11,<4.0"`),
  the pain001 suite's decision for 0.0.75: 3.10 reaches end of life in
  October 2026, and current hypothesis releases need 3.11, which broke
  Dependabot's resolver for siblings on a 3.10 floor. CI tests 3.11 to
  3.14; ruff, black and mypy target 3.11; the `tomli` backport and the
  3.10 branch in `scripts/check_suite_consistency.py` are gone, and
  `poetry.lock` and the 3.11 requirement sets are re-locked (only the
  packages for 3.10 leave). pip keeps 3.10 users on pain001-mcp 0.0.74.

## [0.0.74] - 2026-10-20

Hygiene release: every advised dependency floored in the manifest,
every CI and container install pinned, a complexity gate, and Atheris
fuzzing of the text-taking tools.

### Security

- Constrain the advised runtime dependencies so no affected release can
  resolve: `mcp >= 1.30.0, != 2.0.*, != 2.1.*` (GHSA-84m7-p3x7-pcfv,
  streamable HTTP), `httpx2 >= 2.12.0`, `httpcore2 >= 2.10.0`,
  `pyjwt[crypto] >= 2.15.0`, `cryptography >= 50.0.0` and
  `opentelemetry-api >= 1.45.1` (GHSA-xcq7-p3pf-p88h). The earlier
  fixes (#107-#109) only moved `poetry.lock`.
- Floor `certifi >= 2026.10.19` in the release build tooling
  (`requirements/build.in`, PYSEC-2026-4320); `build.txt` had resolved
  2026.7.22.
- Pin every `pip install` in the workflows and the Dockerfile by hash
  (`requirements/{runtime,ci,docs,fuzz}.txt`, installed through
  `scripts/ci-install.sh`) and the `python:3.14-slim` base image by
  digest (OpenSSF Scorecard Pinned-Dependencies).

### Added

- Atheris fuzzing of the text-taking tools (`fuzz/fuzz_tools.py`,
  `fuzz.yml`), with a seeded run of the same harness in the test suite.
- A complexity gate (`scripts/check_complexity.py`, complexipy) against
  committed baselines that may only shrink; `make complexity`.

### Changed

- Require `pain001 >= 0.0.74, < 1`: the family releases 0.0.74 together,
  the core first. The floor had stayed at 0.0.71.
- Require `pain001-loader-mt101 >= 0.0.74, < 1`, the first release that
  parses MT101 block-4 envelopes in linear time (GHSA-phvr-mjg8-m2qq). The
  floor had been 0.0.1.
- Dependencies: mcp 2.3.0, mypy 2.4.0, ruff 0.17.1, black 26.10.1,
  tomli 2.5.0, types-jsonschema 4.26.0.20261006, virtualenv 21.14.11 in
  the build set, and the github-actions group (upload-artifact 7.0.2,
  setup-node 7.1.0, scorecard-action 2.5.0, codeql-action 4.39.0,
  sbom-action 0.24.3).
- The Docker build takes the core branch as `PAIN001_REF` instead of a
  pip spec in `PAIN001_PIP_SPEC`.
- `CITATION.cff` carries the current version again (it had stayed at
  0.0.72).
- README badges follow the canonical layout; the Build badge points at
  the `ci.yml` workflow and the Docs badge is a valid static badge.

### Fixed

- The suite-consistency check compared this tree with the core's PyPI
  version and so reported a released tree as never released.
- Quoted the error-output description in `.github/ISSUE_TEMPLATE/bug_report.yml`;
  the unquoted `{"error": ...}` made the file invalid YAML, so GitHub could not
  load the bug-report form. `tests/test_repository_yaml.py` now parses every
  shipped YAML file.
- `.pre-commit-config.yaml` now runs ruff, black and mypy from the Poetry
  environment, so hook versions follow `poetry.lock`. The old pinned hooks
  (black 24, ruff 0.4, an isolated mypy without dependencies) failed on a clean
  tree and rewrote the vendored `tests/test_suite_conformance.py`, the rendered
  README and the parser fixtures.
- Docstrings of `simulate_payment_batch` and `stage_payment_batch` now render
  their numbered lists in the API reference without docutils errors.

## [0.0.73] - 2026-10-04

### Added

- Added animated terminal demo (`.github/demo.gif`) and `.github/demo.tape` with `make demo` target.
- Added normalized dual-licensing structure with `LICENSES/Apache-2.0.txt` and `LICENSES/MIT.txt`.

### Changed

- Updated `glama.json` manifest with normalized `Apache-2.0 OR MIT` SPDX license and bumped version to `0.0.73`.

## [0.0.72] - 2026-09-28

Aligns on pain001 0.0.72: ISO 20022 schemas and Schematron validation rules,
SLSA Level 3 provenance attestations, and dual-control simulation tools.

### Added

- Dual-control execution tools: `stage_payment_batch`, `simulate_clearing`,
  and `commit_payment_batch` MCP tools to govern autonomous agent execution
  with zero upfront fund movement, fee calculations, risk scores, and
  cryptographic tokens for human-in-the-loop sign-off.
- Multi-rail clearing simulation covering SEPA, FedNow, US-ACH, SWIFT-MX,
  CHAPS, and BACS payment rails before final execution.
- SLSA Level 3 provenance attestations for container images and package distributions.

### Changed

- Version aligned to `0.0.72` across all `pain001` suite packages.
- The README and the documentation index link
  [What is pain.001?](https://pain001.com/pain-001/), an explainer of the
  message's structure, versions and a schema-valid example.

## [0.0.71] - 2026-09-26

Aligns on pain001 0.0.71: request-local CEL policy rules, review-only
correction suggestions, explicit SFTP delivery, and release artifact
inspection.

### Security

- Require patched AnyIO and regenerate runtime/build locks to address the
  nine Dependabot findings across those manifests (#12–#20).

### Fixed

- Use the coordinated core main branch after merging, as well as matching
  feature branches, across CI, mutation, documentation and image builds.
  Release tags continue to select the declared published dependency.
- Include correction-tool tests in mutation selection and use the matching
  core feature branch in that job; retain the 85% mutation score floor.

### Documentation

- Generate the canonical README, check drift in CI, and replace stale feature,
  tool-count and safety claims with current source-backed guidance.

### Added

- `suggest_record_fix` delegates deterministic, review-only corrections to
  the matching core feature build. Financial fields are always refused;
  older core builds return an actionable error without disabling other tools
  (pain001#185).

- `--transport streamable-http` and `--transport sse`, with `--host` and
  `--port`. Streamable HTTP serves both current protocol revisions
  (2026-07-28 stateless with `server/discover`, and 2025-11-25 with the
  `initialize` handshake) on one endpoint and streams responses as
  server-sent events; `sse` serves the older HTTP+SSE transport. stdio
  stays the default and is unchanged. `--version` prints the version.
  ADR 0004 records the decision and supersedes ADR 0002 (stdio only).

## [0.0.70] - 2026-09-13

Aligns on pain001 0.0.70: importing the core no longer loads its CLI, and
the rail rules behind `validate_payment_scheme` read the CSV pipeline's
column names as well as the short ones.

### Changed

- `pain001` floor raised to `>=0.0.70`.
- Version aligned to `0.0.70` across all five `pain001` packages.

## [0.0.69] - 2026-09-12

Aligns on pain001 0.0.69, the third example-corpus release: the tier 2
and 3 market packs and the pain.001 twin foundation reach
`list_corpus_files` and `get_corpus_file` unchanged.

### Changed

- `pain001` floor raised to `>=0.0.69`.
- Version aligned to `0.0.69` across all five `pain001` packages.

## [0.0.68] - 2026-09-12

Aligns on pain001 0.0.68, the second example-corpus release, and makes
bank variants real in the corpus tools.

### Changed

- `pain001` floor raised to `>=0.0.68`. `list_corpus_files` reports the
  `variant` the core now records, and `get_corpus_file` and
  `get_corpus_provenance` pass the requested variant straight through;
  the 0.0.67 fallback that answered a variant request on an older core
  with an error payload is gone.
- Version aligned to `0.0.68` across all five `pain001` packages.

## [0.0.67] - 2026-09-12

The example corpus reaches the agent tools: the validated pain.001
files pain001 0.0.67 ships, with their provenance, are listable and
readable through MCP.

### Added

- **Example corpus tools.** `list_corpus_files`, `get_corpus_file`,
  `get_corpus_provenance` and `get_corpus_coverage` expose the corpus
  that ships in pain001 from 0.0.67: realistic market scenarios per
  country and rail (with bank variants), the schema coverage sets, each
  file's provenance sidecar and each edition's coverage verdict. They
  delegate to `pain001.corpus`; the dependency floor is now 0.0.67, and
  with an older pain001 they still return an `{"error": ...}` payload
  rather than failing at import.

### Changed

- `pain001` floor raised to `>=0.0.67`, the first release with
  `pain001.corpus`.
- Version aligned to `0.0.67` across all five `pain001` packages.
- `mcp` 2.2.0; `httpx2` and `httpcore2` 2.12.0, which close the six
  Dependabot advisories on the 0.0.66 lock file; `pain001-loader-mt101`
  0.0.65; `cyclonedx-bom` 7.3.1; `poetry` 2.4.3. Dev tools: `ruff`
  0.16.6, `packaging` 26.3, `pytest-benchmark` 5.3.0. GitHub Actions
  group bumped.

## [0.0.66] - 2026-09-12

Aligns the `pain001` suite on `0.0.66`, the core release that adds
cross-record duplicate detection, the `/api/v1/ui` dashboard, GPG
flags and OpenTelemetry spans. Nothing in this package changed.

### Changed

- Version aligned to `0.0.66` across all five `pain001` packages.

## [0.0.65] - 2026-08-29

Aligns the `pain001` suite on one version number, and adds the scheduled
drift check this repository was missing.

### Added

- `scripts/check_suite_consistency.py` and a scheduled `Suite
  Consistency` workflow compare this tree, and every published member of
  the suite, against PyPI. A member left a release behind still installs
  and still passes its own tests; only the index disagrees, and only if
  somebody looks.

### Changed

- Version aligned to `0.0.65` across all five `pain001` packages, which
  had drifted to `0.0.62`, `0.0.64`, `0.0.63`, `0.0.62` and `0.0.63`.
- Refreshed the vendored `tests/test_suite_conformance.py` to the
  current canonical copy. Its drift-check probe now matches the bare
  word `pypi` rather than the hostname, which CodeQL read as an
  incomplete URL sanitisation.

## [0.0.63] - 2026-08-29

Brings this repository onto the **suite conformance gate**.

### Added

- **`benches/bench_generate.py`** - a payroll run is thousands of
  records submitted once, under a cut-off, by a job that must not still
  be running when the window closes.

  **Generation is linear** once the fixed per-call cost has amortised:
  `us/record` settles around 15–25 us, and the one-record row is almost
  entirely fixed cost rather than a scaling signal.

  **`validate_records` costs up to 4.6x `generate_message`** - and that
  is worth a second look. `generate_message` XSD-validates its own output
  before returning, so the standalone validator being several times
  dearer means the two are not doing the same work. Either the extra is
  checking something generation does not, or there is a cheaper path
  being missed. Nothing is changed here; the ratio is now measured and
  watched.

  The **cold-start** cost is reported separately, measured in a fresh
  interpreter, because the XSD compiles once per process and a mean hides
  it entirely.

  Nothing asserts a timing threshold - wall-clock is not comparable
  between machines, and a flaky performance gate teaches people to ignore
  red. CI runs `--quick`, so a benchmark that stops compiling fails the
  build rather than rotting into a file that reads as verified.

- **`tests/test_suite_conformance.py`** - invariants shared by every
  repository in the suite, vendored from one canonical copy and
  checksummed by its own test.

### Changed

- CI lints, formats and runs `benches/` alongside everything else.
- `tomli` (on 3.10) and `packaging` are named as dev dependencies; the
  conformance gate parses `pyproject.toml` and needs both.
- `tests/test_suite_conformance.py` is excluded from black: it is
  generated, and the suite uses three different line lengths.

- **The `pain001` floor moves to `>=0.0.62`**, matching this package's
  own version. Nothing here requires 0.0.62 - the `fast` extra it
  depends on has existed since 0.0.61 - so this is alignment rather than
  a technical requirement: the suite ships one version number, and a
  member requiring an older core than it ships reads as an
  inconsistency even when it resolves fine.

  The trade is that anyone installing this package now takes `pain001`
  0.0.62 or newer rather than 0.0.61 or newer. Both are already
  published together, so in practice nobody is narrowed by it.

  Takes effect in the next release; 0.0.62 shipped with `>=0.0.61`.

## [0.0.62] - 2026-08-21

### Performance

- **The bundled JSON Schema is cached.** `_load_schema` re-read and
  re-parsed it on every call, and the read-only discovery tools do
  essentially nothing else:

  | tool | before | after |
  |---|---|---|
  | `get_required_fields` | 0.0788ms | **0.0002ms** (475x) |
  | `get_input_schema` | 0.0736ms | **0.0001ms** (888x) |

  `validate_identifier` and `list_message_types` never touch the schema
  and are unchanged, which is the control that makes those numbers a
  real effect rather than a measurement artefact.

  **This corrects a decision from 0.0.61**, where the load was left
  uncached because it costs 0.18ms against ~92ms for a 200-record
  `generate_message` - 0.2% of the work. The arithmetic was right and
  the comparison was wrong: `generate_message` is not what those
  milliseconds are a fraction of when a model is calling the discovery
  tools repeatedly.

### Added

- **Benchmarks for the read-only tools**, plus a guard asserting the
  schema is not re-read across repeated calls. At sub-microsecond scale
  a wall-clock threshold cannot detect the cache being deleted; the
  cache-info assertion can.

## [0.0.61] - 2026-08-20

Suite release with `pain001` 0.0.61.

### Performance

- **`generate_message` is ~6x faster.** pain001 0.0.61 validates
  generated XML with libxml2 when `lxml` is installed, and XSD
  validation was 93% of generation cost.

  | | before | after |
  |---|---|---|
  | `generate_message`, 200 records | 93.3ms | **15.4ms** |

### Changed

- **Depends on `pain001[fast]`** rather than plain `pain001`. The
  speed-up above only happens when `lxml` is present, and an MCP server
  answering repeated tool calls is exactly the workload that wants it -
  leaving it to whatever happens to be installed would mean a server
  silently running 6x slower. Measured both ways to confirm that is what
  the extra buys.

- **The `pain001` floor moves to `>=0.0.61`,** because the `fast` extra
  does not exist before then. This is a deliberate raise, not routine
  churn: an extra that the pinned version does not provide installs
  quietly without it.

## [0.0.60] - 2026-08-20

Lockstep release with `pain001` 0.0.60. No functional change in this
package.

`pain001-mcp` is a lockstep member of the suite: its version tracks the
core so an operator can pair `pain001-mcp==X` with `pain001==X` without
consulting a table. `pain001.suite` records which members follow that
rule and `scripts/check_suite_consistency.py` in the core enforces it
daily; leaving this package at 0.0.59 against a 0.0.60 core would open
the same drift that check exists to catch.

The `pain001>=0.0.55` floor is deliberately unchanged. The core's 0.0.60
changes are the SPDX licence headers, the plugin registration of the
bundled schemes and writer, and a pygls 1.x -> 2.x migration confined to
`pain001.lsp.server` - none of which this package imports. It uses
`pain001.async_adapter` and `pain001.constants`, whose public surface is
byte-identical between 0.0.59 and 0.0.60 apart from the version string.
Raising a floor without a reason only narrows what users can resolve.

## [0.0.59] - 2026-08-20

Lockstep release with `pain001` 0.0.59. Brings this package back into
line with the core: it had been published at 0.0.58 against a 0.0.59
core, which is the drift `pain001`'s suite-consistency check now
reports.

### Fixed

- `cryptography` moved to 50.0.0, taking the patched release for the
  high-severity advisory (#34).

### Added

- SWIFT-Z charset option in the charset sanitizer (#22).

### Changed

- Dependency updates: `cyclonedx-bom` 7.3.1, `ruff` 0.16.2, `mypy`
  2.3.0, `pain001-loader-mt101` 0.0.2, the base image to
  `python:3.14-slim`, and the grouped GitHub Actions bump (#28-#33).
- Dependabot config repaired - an invalid key meant github-actions
  updates were never grouped (#27).

## [0.0.58] - 2026-07-30

Backfilled: released and tagged without a changelog entry at the time.

### Changed

- Consolidated dependency updates (#25), and the `poetry.lock`
  regeneration after the `mcp<2` cap.

## [0.0.57] - 2026-07-18

The **security-propagation** cut. Raises the `pain001` floor to pull in
an upstream security fix; no API changes.

### Changed

- **Require `pain001` >= 0.0.55.** Propagates a security fix released in
  pain001 0.0.55 by lifting the dependency floor from `>= 0.0.54`. No
  behavioural change to the 17 tools; the lockfile is regenerated to
  pin the patched release.

## [0.0.56] - 2026-07-16

The **LLM-ergonomic generate** cut. Driven by a real Claude Code
transcript in which the natural first-try call - `amount`/`currency`
keys, a bare `YYYY-MM-DD` date, a JSON boolean `batch_booking`, no
`nb_of_txs` - needed 5+ retries through the iso20022-mcp gateway.
Requires pain001 >= 0.0.54.

### Added

- **Bare family aliases**: `pain.001` -> `pain.001.001.09` and
  `pain.008` -> `pain.008.001.02` are accepted everywhere a
  `message_type` is, and are listed in the parameter's enum.
- **First-try field guide in the tool schema**: the `records` parameter
  of `generate_message` / `generate_message_async` now documents the
  key fields, formats, accepted aliases, computed fields and defaults,
  so an agent can build a correct call without a discovery round-trip.

### Fixed

- **Raised errors -> structured payloads**: `generate_message`,
  `generate_message_async` and `generate_message_from_file` now catch
  the library's `Pain001Error` hierarchy and the XSD `RuntimeError`
  and return a JSON `{"error": ...}` payload that lists *all* missing
  or invalid fields (with element paths on XSD failures) instead of
  leaking one raised KeyError per retry.
- **validate/generate coherence**: `validate_records` canonicalizes
  alias keys (`amount`, `currency`, lower-case IBAN/BIC spellings) the
  same way generation does, so a record that generates cleanly also
  validates cleanly. IBAN/BIC validation itself is unchanged.
- **Unknown message types** name the valid options in the error.

## [0.0.55] - 2026-07-12

The **MT→MX migration** cut. Adds a single new tool that bridges the
legacy SWIFT FIN world to ISO 20022 ahead of the November-2025+ MT/MX
coexistence cutover. 16 tools become 17; no other API changes.

### Added

- **`convert_mt101` tool.** Converts a legacy SWIFT **MT101** (*Request
  for Transfer*) message into pain.001-ready flat records - one record
  per sequence-B transaction, since an MT101 can request many transfers
  in a single message. The output feeds straight into `validate_records`
  / `validate_payment_scheme` and `generate_message` to emit
  `pain.001.001.09` XML. Compute-only (no file I/O); on a malformed or
  incomplete MT101 it returns `{"error": ...}` like the other tools.
  Wraps the newly published
  [`pain001-loader-mt101`](https://pypi.org/project/pain001-loader-mt101/)
  library (`parse_mt101`), added as a runtime dependency.

## [0.0.54] - 2026-07-02

The **discoverability** cut. Registers `pain001-mcp` with the official
Model Context Protocol Registry, adds MCP-spec conformance CI, and
positions the server as part of the ISO 20022 MCP Suite. No functional
or API changes - the same 16 tools, 1 resource, and 1 prompt as
v0.0.53.

### Added

- **Official MCP Registry integration.** `pain001-mcp` is now
  registered with the official Model Context Protocol Registry
  (`registry.modelcontextprotocol.io`) as
  `io.github.sebastienrousseau/pain001-mcp`. A new `server.json` at
  the repo root provides the registry metadata (PyPI package
  identifier, stdio transport), and the README carries an
  `mcp-name: io.github.sebastienrousseau/pain001-mcp` marker that the
  registry uses to verify PyPI package ownership. Discoverable in
  Claude Desktop's built-in "Add server" catalog once the registry
  entry is live.
- **Auto-publish workflow** (`.github/workflows/publish-mcp.yml`).
  Authenticates to the MCP Registry via GitHub OIDC (no secrets
  required) on every `v*.*.*` tag push, syncs the tag version into
  `server.json`, and runs `mcp-publisher publish`. Registry metadata
  now stays in lockstep with each PyPI release automatically.
- **Protocol conformance CI** (`.github/workflows/mcp-inspect.yml`).
  Runs `@modelcontextprotocol/inspector --cli` against `tools/list`,
  `resources/list`, and `prompts/list` on every push and PR. A green
  run is the spec-compliance evidence that enterprise buyers ask for.
- **Glama directory manifest** (`glama.json`). Moves the Glama listing
  from anonymous-crawl into the verified-owner tier so the
  description, tags, and install commands are author-controlled.
- **Suite discoverability.** The README now cross-links the sibling
  banking MCP servers under a "Related MCP Servers" section,
  positioning `pain001-mcp` as part of the ISO 20022 MCP Suite
  alongside `bankstatementparser-mcp`, `camt053-mcp`, `acmt001-mcp`,
  and `noyalib-mcp`.

### Changed

- GitHub repository description and topics refreshed: description now
  positions the server as part of the ISO 20022 MCP Suite; topics
  extended with `mcp-server`, `financial-services`, and `cbpr-plus`.

### No functional / API changes

- Same 16 MCP tools, 1 resource, and 1 prompt as v0.0.53. This release
  is metadata, CI, and discoverability only. Existing Claude Desktop /
  Cursor / Zed configurations continue to work unchanged.

## [0.0.53] - 2026-06-19

### Added

Three new MCP tools that surface previously-CLI-only capabilities of
the `pain001` v0.0.53 public API:

- `migrate_records` - migrate flat records between pain.001 schema
  versions (e.g. `pain.001.001.03` to `.09`). Wraps
  `pain001.migration.VersionMapper`; returns the migrated rows plus a
  `{from, to, migrated}` summary, or an `{error: ...}` payload for
  unsupported versions.
- `validate_xml_against_schema` - validate a raw pain.001 / pain.008
  XML string against its bundled XSD without writing it to disk.
  Wraps `pain001.xml.validate_via_xsd.validate_xml_string_via_xsd`.
- `sanitize_to_iso20022_charset` - transliterate accents and remove
  symbols outside the ISO 20022 Latin set. Wraps
  `pain001.sanitize_to_charset`; returns the cleaned string plus a
  `changed` flag so an agent can surface the diff to the user before
  writing it back.

Total MCP surface: **16 tools** (was 13 in v0.0.52), 1 resource, 1
prompt.

### Changed

- Pinned to `pain001 >= 0.0.53` so the new public-API symbols
  (`sanitize_to_charset`, `VersionMapper`, the SEPA B2B profile,
  Redis-backed stores) are available.

### Quality gates

- pytest: **54 tests**, 100% line + branch coverage (was 47, +7 new).
- interrogate: 100% docstring coverage.
- ruff + black + mypy all clean.

## [0.0.52] - 2026-06-18

### Added

- Initial release of `pain001-mcp`, a Model Context Protocol (MCP) server that
  exposes the [`pain001`](https://github.com/sebastienrousseau/pain001) ISO
  20022 Customer Credit Transfer Initiation library as tools for AI agents and
  assistants
- `pain001-mcp` console script that runs the FastMCP server over stdio
- Eleven MCP tools, all delegating to the `pain001` public API so they
  behave identically to the CLI and REST API:
  - `list_message_types` - list the supported `pain.001` / `pain.008` versions
  - `get_required_fields` - required input fields for a message type
  - `get_input_schema` - full input JSON Schema for a message type
  - `validate_records` - validate flat records against a message type
  - `validate_identifier` - validate an IBAN or BIC
  - `generate_message` - generate a validated `pain.001` XML message
  - `generate_message_async` - async variant for long batches (delegates
    to `pain001.async_adapter.generate_xml_string_async`)
  - `generate_message_from_file` - render directly from a CSV path on
    disk (path-validated by `pain001.security.validate_path`)
  - `list_supported_formats` - list the data formats `pain001` can load
    (CSV, SQLite, JSON, JSONL, Parquet)
  - `parse_camt053` - parse a `camt.053` bank statement XML into
    structured data
  - `parse_pain002` - parse a `pain.002` payment-status report XML into
    structured data
- **Multi-stage `Dockerfile`** - a `python:3.12-slim`-based image runs
  the server over stdio as a non-root `mcp` user, suitable for
  containerised MCP clients (`docker run -i --rm pain001-mcp`).
- **Quality workflows** - `ci.yml` enforces ruff, mypy, the 100% pytest
  coverage gate, the 100% docstring gate, and the example scripts on
  Python 3.10/3.11/3.12; `security.yml` runs bandit + pip-audit;
  `codeql.yml` runs GitHub's CodeQL Python analysis weekly.
- **Security policy** (`SECURITY.md`) describing the threat model,
  hardening (`validate_path` enforcement, defused XML parsing, no
  network listener, no secrets), and disclosure contact.
- `scripts/verify_versions.py` - pre-release script asserting
  `__version__`, `pyproject.toml`, and `CHANGELOG.md` agree.
- Graceful error handling: tools return an `{"error": ...}` payload on a
  `ValueError` (or a `pain001.exceptions` subclass thereof) rather than
  raising
- Python 3.10+ support; depends on `pain001` (>=0.0.52) and `mcp` (>=1.2)
- Runnable examples (`examples/01_mcp_tools.py`,
  `examples/02_validate_pipeline.py`, `examples/03_parse_bank_replies.py`)
  invoking the tools in-process, plus bundled `camt.053` / `pain.002`
  fixtures for offline reproducibility
- **Quality gates pinned at 100%** from the initial release:
  - `pytest --cov=pain001_mcp --cov-branch --cov-fail-under=100` (40 tests
    exercising every line and branch in `pain001_mcp/server.py`,
    including async tools, file-driven generation, path-traversal
    regressions on the bank-reply parsers, and an end-to-end stdio
    handshake driven by the official MCP `ClientSession`)
  - `interrogate --fail-under=100` for module and function docstring
    coverage
  - Every example script is also exercised by pytest so breakage is
    caught at the test-suite level
- Versioning aligned with `pain001` and `pain001-lsp`: the three packages
  in the suite ship under matching release numbers

[0.0.75]: https://github.com/sebastienrousseau/pain001-mcp/releases/tag/v0.0.75
[0.0.74]: https://github.com/sebastienrousseau/pain001-mcp/releases/tag/v0.0.74
[0.0.73]: https://github.com/sebastienrousseau/pain001-mcp/releases/tag/v0.0.73
[0.0.72]: https://github.com/sebastienrousseau/pain001-mcp/releases/tag/v0.0.72
[0.0.54]: https://github.com/sebastienrousseau/pain001-mcp/releases/tag/v0.0.54
[0.0.53]: https://github.com/sebastienrousseau/pain001-mcp/releases/tag/v0.0.53
[0.0.52]: https://github.com/sebastienrousseau/pain001-mcp/releases/tag/v0.0.52
