<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com> -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Packaging notes for distribution maintainers

This page is addressed to people packaging `pain001-mcp` for an operating
system distribution, an internal artifact registry, or a container image. End
users install from PyPI (`python -m pip install pain001-mcp`); see the
[README](readme.md).

## Licence grant

Dual-licensed under `Apache-2.0 OR MIT`, at the recipient's option. Built
wheels and source distributions carry the PEP 639 metadata field
`License-Expression: Apache-2.0 OR MIT` together with `LICENSE`,
`LICENSES/Apache-2.0.txt` and `LICENSES/MIT.txt`. Every source, script and
documentation file carries an SPDX license header.

## Minimum toolchain policy

Python 3.11 or newer (`>=3.11,<4.0`); see [Toolchain policy](POLICIES.md).
`pain001-mcp` is pure Python with no compiled extensions of its own. CI
exercises Python 3.11, 3.12, 3.13 and 3.14 on Linux (`ubuntu-latest`) and
macOS (`macos-latest`). Raising the Python floor requires a coordinated suite
decision with [`pain001`](https://github.com/sebastienrousseau/pain001).

## Dependency pin model

- `pyproject.toml` declares bounded dependency ranges, with explicit security
  floors for `mcp`, `anyio`, `httpx2`, `httpcore2`, `pyjwt`, `cryptography`
  and `opentelemetry-api`.
- `poetry.lock` pins the full dependency graph. `dependency-baseline.json` and
  `scripts/check_dependencies.py` enforce a non-increasing locked package
  ceiling on every CI run.
- `requirements/*.txt` provide SHA-256 hash-pinned dependency sets (`pip
  install --require-hashes`) for container builds, CI, Sphinx docs, SBOM
  generation and Atheris fuzzing.

## Building, staging and reproducible verification

Build the wheel and sdist reproducibly with `SOURCE_DATE_EPOCH`:

```bash
SOURCE_DATE_EPOCH="$(git log -1 --format=%ct)" poetry build
make reproducible
```

`make reproducible` builds the wheel and source archive twice into clean
directories and verifies matching SHA-256 digests across both runs.

`GNUmakefile` implements the Unix `PREFIX` (default `/usr/local`) and `DESTDIR`
staging contract for the console launcher, generated manpage
(`pain001-mcp(1)`) and shell completions (`bash`, `zsh`, `fish`):

```bash
make DESTDIR=/tmp/pain001-mcp-stage PREFIX=/usr/local install
```

## Offline test execution

Run the full test suite offline from a tagged checkout with all dependencies
pre-installed from `poetry.lock` or a local wheelhouse:

```bash
poetry run pytest --no-cov -q
poetry run python scripts/replay_fuzz_corpus.py
```

`tests/test_check_suite_consistency.py` and `tests/test_release_notes.py` stub
all network calls; `scripts/check_suite_consistency.py` queries PyPI only in
its standalone scheduled workflow and is never invoked by `pytest`.

## Recipes, Repology and static binaries

Reference packaging recipes live under
[`pkg/`](https://github.com/sebastienrousseau/pain001-mcp/tree/main/pkg)
(`deb/`, `rpm/`, `brew/`, `nix/`, `aur/`).

- **Standalone static binaries (`musl`)**: not applicable. `pain001-mcp` is a
  pure-Python console entry point over the `pain001` Python library rather
  than a compiled native executable; universal `py3-none-any` wheels and
  digest-pinned multi-arch OCI images are the portable artifacts.
- **Repology tracking**: not yet active. A Repology badge is added only after
  two or more downstream distributions index `pain001-mcp`.

## Signature and provenance verification

Every release tag is SSH-signed (`KEYS.asc`), and every GitHub release attaches
keyless Cosign signatures (`.sig`, `.pem`), SLSA Build Level 3 provenance
attestations, CycloneDX and SPDX SBOMs, and `pain001-mcp-<version>.facts.json`.
Verification commands are documented in
[`pkg/VERIFY.md`](https://github.com/sebastienrousseau/pain001-mcp/blob/main/pkg/VERIFY.md).
