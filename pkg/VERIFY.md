<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com> -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Verifying a pain001-mcp release

Every release is built in GitHub Actions from an SSH-signed tag and ships with
signatures, SLSA provenance and SBOMs so you can verify artifact origin and
integrity.

## 1. Signed git tag

```bash
git clone https://github.com/sebastienrousseau/pain001-mcp
cd pain001-mcp
git config gpg.ssh.allowedSignersFile KEYS.asc
git verify-tag v0.0.98
```

## 2. PyPI wheel, sdist and SLSA provenance

`pain001-mcp` publishes with PyPI Trusted Publishing (OIDC) and GitHub build
provenance attestations:

```bash
python -m pip download pain001-mcp==0.0.98 --no-deps -d dist/
shasum -a 256 dist/*
gh attestation verify dist/pain001_mcp-0.0.98-py3-none-any.whl --owner sebastienrousseau
```

## 3. Keyless Cosign signatures

Every GitHub release attaches `.sig` and `.pem` bundles signed via Sigstore
Fulcio and Rekor:

```bash
cosign verify-blob \
  --certificate dist/pain001_mcp-0.0.98-py3-none-any.whl.pem \
  --signature dist/pain001_mcp-0.0.98-py3-none-any.whl.sig \
  --certificate-identity-regexp "https://github.com/sebastienrousseau/pain001-mcp/.github/workflows/release.yml@refs/tags/v0.0.98" \
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com" \
  dist/pain001_mcp-0.0.98-py3-none-any.whl
```

## 4. SBOMs and release facts

Each release attaches:

- `pain001-mcp-v0.0.98.cdx.json` (CycloneDX SBOM)
- `pain001-mcp-v0.0.98.spdx.json` (SPDX SBOM)
- `pain001-mcp-v0.0.98.licenses.json` (dependency licences)
- `pain001-mcp-0.0.98.facts.json` (registered tools, resources, prompts and version floors)

## 5. Container image

```bash
gh attestation verify oci://ghcr.io/sebastienrousseau/pain001-mcp:0.0.98 \
  --owner sebastienrousseau
```
