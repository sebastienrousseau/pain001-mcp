<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com> -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# pkg/

Distribution recipes and verification instructions for `pain001-mcp`, one
directory per packaging ecosystem:

| Format | Status | Location |
| :--- | :--- | :--- |
| PyPI wheel and sdist | Shipped on every signed tag (OIDC, SLSA provenance, CycloneDX and SPDX SBOMs) | `.github/workflows/release.yml` |
| Container image (GHCR, multi-arch, attested) | Shipped on every signed tag and on `main` | `.github/workflows/docker.yml`, `Dockerfile` |
| Debian / Ubuntu (`deb`) | Reference packaging metadata | [`deb/`](deb/) |
| Fedora / RHEL (`rpm`) | Reference RPM spec | [`rpm/pain001-mcp.spec`](rpm/pain001-mcp.spec) |
| Homebrew (`brew`) | Reference tap formula | [`brew/pain001-mcp.rb`](brew/pain001-mcp.rb) |
| Nix (`nix`) | Reference `buildPythonApplication` expression | [`nix/package.nix`](nix/package.nix) |
| Arch Linux (`aur`) | Reference `PKGBUILD` | [`aur/PKGBUILD`](aur/PKGBUILD) |
| Standalone static binaries (`musl`) | Not applicable: `pain001-mcp` is a pure-Python entry point | see [`docs/packaging.md`](../docs/packaging.md) |

- [`VERIFY.md`](VERIFY.md): verify signed tags, PyPI wheels, SLSA provenance,
  CycloneDX SBOMs, container attestations and commits.
- [`../docs/packaging.md`](../docs/packaging.md): toolchain floor, dependency
  pin model, reproducible builds and offline test execution.
