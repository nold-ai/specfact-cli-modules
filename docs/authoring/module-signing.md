---
layout: default
title: Module Signing and Key Rotation
permalink: /authoring/module-signing/
redirect_from:
  - /guides/module-signing-and-key-rotation/
description: Runbook for signing bundled modules, placing public keys, rotating keys, and revoking compromised keys.
keywords: [signing, security, verification, trust, modules]
audience: [solo, team, enterprise]
expertise_level: [advanced]
---

# Module Signing and Key Rotation

This runbook defines the repeatable process for signing bundled modules and verifying signatures in SpecFact CLI.

## Key Placement

Repository/public key path used by CLI verification:

- `resources/keys/module-signing-public.pem` (repository source path)

Runtime key resolution order:

1. Explicit key argument (internal verifier calls)
2. `SPECFACT_MODULE_PUBLIC_KEY_PEM`
3. Bundled key file at `resources/keys/module-signing-public.pem` (source) or `specfact_cli/resources/keys/module-signing-public.pem` (installed package)

Never store private signing keys in the repository.

## Generate Keys

Ed25519 (recommended):

```bash
openssl genpkey -algorithm ED25519 -out module-signing-private.pem
openssl pkey -in module-signing-private.pem -pubout -out module-signing-public.pem
```

RSA 4096 (supported):

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:4096 -out module-signing-private.pem
openssl pkey -in module-signing-private.pem -pubout -out module-signing-public.pem
```

## Sign Bundled Modules

Preferred (strict, with private key):

- **Key file**: `--key-file <path>` or set `SPECFACT_MODULE_PRIVATE_SIGN_KEY_FILE` (or legacy `SPECFACT_MODULE_SIGNING_PRIVATE_KEY_FILE`).
- **Inline PEM**: Set `SPECFACT_MODULE_PRIVATE_SIGN_KEY` (or legacy `SPECFACT_MODULE_SIGNING_PRIVATE_KEY_PEM`) to the PEM string; no file needed. Useful in CI where the key is in a secret.
- **Payload mode**: Use `--payload-from-filesystem` so the payload matches verify and publish tarball excludes (`.git`, `tests`, cache dirs).

```bash
KEY_FILE="${SPECFACT_MODULE_PRIVATE_SIGN_KEY_FILE:-.specfact/sign-keys/module-signing-private.pem}"
python scripts/sign-modules.py --key-file "$KEY_FILE" --payload-from-filesystem packages/*/module-package.yaml
```

Encrypted private key options:

```bash
# Prompt interactively for passphrase (TTY)
python scripts/sign-modules.py --key-file "$KEY_FILE" --payload-from-filesystem packages/specfact-backlog/module-package.yaml

# Explicit passphrase flag (avoid shell history when possible)
python scripts/sign-modules.py --key-file "$KEY_FILE" --payload-from-filesystem --passphrase '***' packages/specfact-backlog/module-package.yaml

# Passphrase over stdin (CI-safe pattern)
printf '%s' "$SPECFACT_MODULE_PRIVATE_SIGN_KEY_PASSPHRASE" | \
  python scripts/sign-modules.py --key-file "$KEY_FILE" --payload-from-filesystem --passphrase-stdin packages/specfact-backlog/module-package.yaml
```

Versioning guard:

- The signer enforces module version increments for changed module contents.
- If module files changed and version is unchanged, signing fails until version is bumped.
- Override exists for exceptional local workflows: `--allow-same-version` (not recommended).
- Module versions are independent from CLI package version; bump only modules whose payload changed.

Changed-modules automation (recommended for release prep):

```bash
# Bump changed modules by patch and sign only those modules
hatch run python scripts/sign-modules.py \
  --key-file "$KEY_FILE" \
  --payload-from-filesystem \
  --changed-only \
  --base-ref origin/dev \
  --bump-version patch

# Verify after signing (must match sign payload mode). This matches dev-targeting CI: checksum +
# version policy only—dev CI omits --require-signature:
hatch run python scripts/verify-modules-signature.py --payload-from-filesystem --enforce-version-bump --version-check-base origin/dev

# Main-equivalent (strict) verification: dev CI does not run this, but use it locally when you want
# cryptographic signatures enforced like on main. Same verifier flags as above, plus
# --require-signature. Example with --version-check-base origin/dev (typical feature → dev PR);
# before merging to main, point --version-check-base at origin/main so version policy matches the
# integration target:
hatch run python scripts/verify-modules-signature.py --require-signature --payload-from-filesystem --enforce-version-bump --version-check-base origin/dev
hatch run python scripts/verify-modules-signature.py --require-signature --payload-from-filesystem --enforce-version-bump --version-check-base origin/main
```

Wrapper for single manifest:

```bash
bash scripts/sign-module.sh --key-file "$KEY_FILE" packages/specfact-backlog/module-package.yaml
# stdin passphrase:
printf '%s' "$SPECFACT_MODULE_PRIVATE_SIGN_KEY_PASSPHRASE" | \
  bash scripts/sign-module.sh --key-file "$KEY_FILE" --passphrase-stdin packages/specfact-backlog/module-package.yaml
```

Local test-only unsigned mode:

```bash
python scripts/sign-modules.py --allow-unsigned --payload-from-filesystem packages/specfact-backlog/module-package.yaml
```

## Verify Signatures Locally

Checksum + version enforcement (matches **`dev`** / feature CI and pre-commit when not on `main`):

```bash
python scripts/verify-modules-signature.py --payload-from-filesystem --enforce-version-bump
```

Strict verification (checksum + **signature** required, matches **`main`** CI):

```bash
python scripts/verify-modules-signature.py --require-signature --payload-from-filesystem --enforce-version-bump
```

With explicit public key file:

```bash
python scripts/verify-modules-signature.py --require-signature --payload-from-filesystem --enforce-version-bump --public-key-file resources/keys/module-signing-public.pem
```

## CI Enforcement

`pr-orchestrator.yml` job **`verify-module-signatures`** always runs with `--payload-from-filesystem --enforce-version-bump`. It adds **`--require-signature` only when the pull request or push targets `main`**. For **`dev`** and feature work, the job still enforces checksums and version bumps so unsigned manifests can land on `dev`; signatures are expected by the time changes reach **`main`**.

### Signature checks in CI

The `sign-modules.yml` workflow verifies manifests with the tracked replacement public key. PR reviews leave contributor branches untouched. On protected `main` pushes, **Assert signing reproducibility** uses the `module-signing` environment to reproduce V2 signatures and check frozen bundles against the cutoff. The job writes no signatures to the repository.

### Verify the V2 signing key

From the Modules repository, dispatch the registered workflow on protected `dev`:

```bash
gh workflow run sign-modules.yml --ref dev -F key_preflight=true
```

In the workflow run, confirm the commit matches the intended `dev` head and **Verify replacement signing key** passed. That job verifies a disposable challenge against the pinned replacement public key. It performs key verification only.

### Pre-commit

The first pre-commit hook runs **`scripts/pre-commit-verify-modules-signature.sh`**, which mirrors CI: **`--require-signature` on branch `main`**, or when **`GITHUB_BASE_REF=main`** in Actions pull-request contexts; otherwise it verifies payload checksums and version bumps without requiring a signature. On non-main branches, an existing signature with no locally available public key is not treated as checksum drift. If repair is needed, the hook runs `sign-modules.py --staged-only --base-ref HEAD --bump-version patch --allow-unsigned --payload-from-filesystem` (patch-bumping versions that still match `HEAD`) and re-stages only manifests for module payloads staged in the pending commit; it never rewrites unrelated manifests. It does **not** rewrite **`registry/`** (publish workflows own signed artifacts and index updates). **`yaml-lint`** allows a semver **ahead** manifest vs **`registry/index.json`** until **`publish-modules`** reconciles.

#### Provision an independent local review image

When the legacy reviewer has no admitted local capsule, prepare the independent Linux reviewer from a trusted Dev commit. Run the following in a Bash shell from this repository after fetching `origin/dev`.

```bash
(
  set -euo pipefail
  dev=$(git rev-parse refs/remotes/origin/dev)
  build_context=$(mktemp -d)
  trap 'rm -rf -- "$build_context"' EXIT
  git show "$dev:scripts/native-pre-commit-review.Dockerfile" > "$build_context/Dockerfile"
  git show "$dev:pyproject.toml" > "$build_context/pyproject.toml"
  git show "$dev:.github/workflows/native-pr-review.yml" > "$build_context/native-pr-review.yml"
  git show "$dev:packages/specfact-code-review/src/specfact_code_review/resources/contracts/pr-range-v1-toolchain-lock.json" > "$build_context/analyzer-lock.json"
  git show "$dev:.github/patches/crosshair-0.0.109-native-review.patch" > "$build_context/crosshair.patch"
  git show "$dev:tests/fixtures/portable-runtime/hatch-bootstrap-companion/hatch.toml" > "$build_context/hatch-bootstrap.toml"
  docker build --platform linux/amd64 --build-arg "DEV_REV=$dev" \
    --iidfile "$build_context/image-id" --tag specfact-native-commit-review:dev "$build_context"
  image=$(cat "$build_context/image-id")
  [[ "$image" =~ ^sha256:[0-9a-f]{64}$ ]]
  git config --local specfact.nativeReviewImage "$image"
)
```

The recipe pins the Docker Official Python base image and records the protected Dev commit as the image revision. It uses the hosted analyzer pins and verifies the CrossHair patch inputs and outputs. The published CLI installs the signed Code Review 0.51.2 reviewer from the official marketplace. The build also fetches the protected Hatch fixture wheels for offline review. Record the image ID with commit evidence.

The independent image is used with the default changed-line policy. Explicit full and shadow modes use the existing review route. The image registration lives in local Git configuration outside the staged tree. An environment override must match that registration. A failed provisioning command preserves the current registration. The network-disabled runner receives a disposable copy of the exact staged subject with Docker proxy defaults cleared. It writes the independent result to `.specfact/reports/native-pre-commit-review.json`. Git signs the commit after the ordinary hooks pass.

## Rotation Procedure

1. Generate new keypair in secure environment.
2. Replace `resources/keys/module-signing-public.pem` with new public key.
3. Re-sign all bundled module manifests with the new private key.
4. Run verifier locally: `python scripts/verify-modules-signature.py --require-signature --payload-from-filesystem`.
5. Commit public key + re-signed manifests in one change.
6. Merge to `dev`, then `main` after CI passes.

## Revocation Procedure

If a private key is compromised:

1. Treat all signatures from that key as untrusted.
2. Generate new keypair immediately.
3. Replace public key file in repo.
4. Re-sign all bundled modules with new private key.
5. Merge emergency fix branch and invalidate prior release artifacts operationally.

Current limitation:

- Runtime key-revocation list support is not yet implemented.
- Revocation is currently handled by rotating the trusted public key and re-signing all bundled manifests.
