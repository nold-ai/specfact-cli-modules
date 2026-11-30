## Decision

Keep the reviewed archives under `registry/candidates/v2-cutover/`. The inventory fixes each candidate identity, version, archive SHA-256, and installed tree SHA-256. Core can pin the candidate path at a reviewed Modules commit. The live catalog continues to resolve its existing production paths.

On a later protected `main` dispatch, the publisher can select the three bundles explicitly. It matches each candidate by module and version, requires the candidate archive to match the inventory and checksum sidecar, and compares every archive member with the files in the V2-verified source package. It promotes the original archive bytes and validates the detached copy of the manifest signature. Other versions keep the V2 signing and packaging checks. The workflow retains its existing registry PR as the publication boundary.

The operator authorized preparation and asked to keep publication gated until review. In this change, a default dispatch is inert. The enabled publication job requires the repository switch, explicit dispatch consent, a protected `main` ref, and the `module-signing` environment. GitHub environment settings are operational prerequisites and are outside this change.

Staging directly at the production paths would collide with the immutable destination check. Rebuilding the candidates could produce different compressed bytes, even with an unchanged signed manifest. Separate candidate paths and promotion reuse the existing publication job and keep the first milestone to a local verifiable registry update for the three signed archives.

The pinned dev baseline has different Code Review 0.51.4 bytes at the production path. The workflow rejects a reviewed candidate when the registry already has different bytes for the same version. Carry the reviewed source, workflow, and candidates to protected main without importing dev registry state, so the subsequent registry PR can publish all three versions from main.
