## Why

The three verified V2 module archives need a reviewable source before production publication. Pushes to protected branches can currently enter the publication job when its repository switch is enabled.

## What changes

- Stage the exact signed Project, Code Review, and Codebase archives, checksums, and manifest signatures outside the active registry paths.
- Require explicit publish consent on a protected `main` dispatch. Keep the existing repository switch and protected signing environment.
- Promote the reviewed bytes for the three staged versions. Keep the V2 key, version, and immutable destination checks.
- Open a normally checked registry PR for review before the main registry changes.

## Scope

The cutover preparation changes neither `registry/index.json` nor the package manifests. The paired Core change owns installed admission and rollback. This change does not dispatch publication, change GitHub settings, or release a module.

Tracked in [Modules #534](https://github.com/nold-ai/specfact-cli-modules/issues/534).
