---
layout: default
title: Publishing Modules
permalink: /authoring/publishing-modules/
redirect_from:
  - /guides/publishing-modules/
description: Package and publish SpecFact modules to a registry (tarball, checksum, optional signing).
keywords: [publishing, registry, tarball, checksum, modules]
audience: [solo, team, enterprise]
expertise_level: [advanced]
---

# Publishing modules

This guide describes how SpecFact modules are validated and published into this repository's registry (`registry/index.json`, `registry/modules/`, `registry/signatures/`).

## Module structure

Your module must have:

- A directory containing `module-package.yaml` (the manifest).
- Manifest fields: `name`, `version`, `commands` (required). For marketplace distribution, use `namespace/name` (e.g. `acme-corp/backlog-pro`) and optional `publisher`, `tier`.

Recommended layout:

```text
<module-dir>/
  module-package.yaml
  src/
    __init__.py
    commands.py   # or app.py, etc.
```

Official bundles may also ship **bundle-owned resources** next to the manifest (included in the signed module payload), for example:

- `resources/prompts/` — workflow prompt templates and `resources/prompts/shared/` companion files referenced by relative paths from those prompts
- `resources/templates/backlog/field_mappings/` — backlog field-mapping seed YAML copied by init/install flows (mirrored under `src/<python_package>/resources/...` when the runtime must resolve them via `find_package_resources_path`)

Any change under `resources/` is part of the module payload: bump `version` in `module-package.yaml` and re-sign integrity metadata the same way as for code changes.

Exclude from the package: `.git`, `__pycache__`, `tests`, `.pytest_cache`, `*.pyc`, `*.pyo`.

## Script: publish-module.py

Use `scripts/publish-module.py` as a publish pre-check (monotonic version and manifest/registry consistency):

```bash
python scripts/publish-module.py --bundle specfact-backlog
python scripts/publish-module.py --bundle backlog
```

The script validates:

- target bundle exists under `packages/`
- manifest version is valid
- manifest version is greater than current `registry/index.json` `latest_version`
- `core_compatibility` is present/reviewed (warning)

## Signing (optional)

For runtime verification, sign the manifest so the tarball includes integrity metadata:

- **Environment**: Set `SPECFACT_MODULE_PRIVATE_SIGN_KEY` (inline PEM) and `SPECFACT_MODULE_PRIVATE_SIGN_KEY_PASSPHRASE` if the key is encrypted. Or use `--key-file` and optionally `--passphrase` / `--passphrase-stdin`.
- **Re-sign after changes**: Run `scripts/sign-modules.py` on the manifest (and bump version if content changed). See [Module signing and key rotation](/authoring/module-signing/).

## GitHub Actions workflow

Run `publish-modules` from protected `main` when you intend to prepare a registry PR. A default dispatch skips the publishing job. For a production publication, set `publish` to true. The job also requires `MODULE_PUBLICATION_ENABLED=true` and approval in the protected `module-signing` environment.

Set `bundles` to select specific packages. Leave it empty to include packages with newer manifest versions than the main registry. The workflow verifies the V2 signing key and checks that every new version and artifact path is available. It then prepares a PR against `main` with the signed archives, sidecars, and index updates. Approve the automated PR's workflow runs if GitHub requires approval, then review and merge the registry PR through the normal branch protections.

### V2 cutover candidates

The three reviewed archives are in `registry/candidates/v2-cutover/`. The inventory records their archive and installed tree digests. The production publisher compares each candidate with its V2-signed source and copies the original archive bytes and sidecars into the registry PR.

The dev registry already has different bytes at the Code Review 0.51.4 archive path. Before dispatching, promote the reviewed source, workflow, and candidate files through a protected main PR that preserves main's registry index, artifacts, and signatures. Check that the three selected versions are above the main registry versions and their production paths are free. Use the explicit bundle list `specfact-project,specfact-code-review,specfact-codebase`. A conflicting version fails the publication job. Keep the corresponding Core change and its rollback proof available for review before publication.

## Best practices

- Bump module `version` in `module-package.yaml` whenever payload or manifest content changes; keep versions immutable for published artifacts.
- Use `namespace/name` for any module you publish to a registry.
- Before releasing from **`main`**, run `scripts/verify-modules-signature.py --require-signature --enforce-version-bump --payload-from-filesystem` (or your registry’s policy). On **`dev`**, only signature strictness differs: CI may accept checksum-only manifests (omit `--require-signature`), but when signed module assets or manifests are in play you should still run `scripts/verify-modules-signature.py --enforce-version-bump --payload-from-filesystem` so version bumps stay enforced; add `--require-signature` when you want the same bar as **`main`** before promotion.
- Prefer `--download-base-url` and `--index-fragment` when integrating with a custom registry index.

## See also

- [Module marketplace](/guides/module-marketplace/) – Discovery, trust, and security.
- [Module signing and key rotation](/authoring/module-signing/) – Keys, signing, and verification.
- [Custom registries](/authoring/custom-registries/) – Adding and configuring registries for install/search.
