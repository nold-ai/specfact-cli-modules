## Decision

Use the existing registered `sign-modules.yml` workflow. Its `key_preflight` dispatch input defaults to false. The preflight job requires an explicit true value, a manual dispatch, and a protected dev or main branch. The existing public verification job remains independent and still reports its required check.

Move the existing OpenSSL challenge into this job. A reusable workflow would introduce explicit environment secret forwarding. Defining the job directly uses the existing environment protection and keeps V2 credentials local to the proof step.

## Acceptance

After the change lands on protected dev, a maintainer can dispatch `sign-modules.yml` at that branch with `key_preflight=true`. Inspect the `Verify replacement signing key` job in the run at the merged commit. A successful job verifies only a short-lived challenge against the pinned replacement public key.

## Local review

Provision the local Linux review image independently of the candidate. When a maintainer selects the image by immutable ID, the ordinary hook runs the exact Dev controller and verifies that the installed official reviewer is signed. It reconstructs the staged source in a disposable checkout, with a read-only controller mount and no host Git or signing configuration. The required hosted native check remains in the PR workflow.
