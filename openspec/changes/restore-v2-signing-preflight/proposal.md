## Why

GitHub Actions requires a manually dispatchable workflow to exist on the default branch. The replacement key preflight is present on protected dev, but its standalone workflow is absent on main. A maintainer needs to verify the configured key from protected dev independently of the promotion PR.

## What Changes

- Move the existing replacement key proof into the registered signature verification workflow as an explicit opt-in dispatch.
- Keep the proof independent of package verification and publication. Use the existing protected environment and discard the test signature on exit.

## Capabilities

### Modified Capabilities

- `ci-integration`: Make the replacement signing key preflight reachable on protected branches.

### Added Capabilities

- `local-native-pre-commit`: Run the independent signed native review in the ordinary local hook when a maintainer configures its isolated tool image.

## Impact

The GitHub workflow and CI tests change. Package payloads, trust keys, registry entries, and the publisher require no changes.
