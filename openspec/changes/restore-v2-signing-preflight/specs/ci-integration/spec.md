## ADDED Requirements

### Requirement: Protected replacement signing key preflight

The registered module signature verification workflow SHALL make the replacement signing key proof available as an opt-in manual dispatch on protected dev or main. The proof job SHALL use read-only repository permissions, environment-scoped V2 credentials, and the tracked replacement public key pinned by the environment.

#### Scenario: Maintainer requests a preflight on a protected branch

- **WHEN** a maintainer dispatches the registered workflow on protected dev or main with key preflight enabled
- **THEN** the proof job checks that its encrypted replacement private key can sign a disposable challenge verified by the pinned public key
- **AND** it removes proof files on exit and writes no package or registry data.

#### Scenario: Event or ref falls outside the proof policy

- **WHEN** the event is not a manual dispatch, the preflight is not explicitly enabled, or the ref is not protected dev or main
- **THEN** the proof job does not run
- **AND** the existing signature verification jobs retain their trigger and permission rules.
