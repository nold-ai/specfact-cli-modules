## ADDED Requirements

### Requirement: Production publication requires explicit protected main dispatch

The publication workflow SHALL run its write-capable job only after manual dispatch on protected `main` with explicit publish consent, the repository publication switch enabled, and the protected `module-signing` environment. The job SHALL prepare a registry PR for review and checks before the main registry changes.

#### Scenario: An event lacks publication consent
- **WHEN** a branch is pushed or a dispatch lacks consent, an enabled switch, or a protected main ref
- **THEN** the workflow does not run its publishing job

#### Scenario: A maintainer requests publication
- **WHEN** the protected main dispatch has explicit consent and the publication switch is enabled
- **THEN** the deployment requires the module-signing environment
- **AND** the publisher prepares a registry PR for review and normal checks

### Requirement: Reviewed V2 candidate bytes are promoted without rebuilding

The workspace SHALL stage the three signed cutover candidates outside the active registry paths. When the selected package version matches a candidate, the publisher SHALL verify the V2 source signature, the candidate inventory and sidecars, and the exact archive member contents before promoting the reviewed bytes. Published versions and artifact destinations SHALL remain immutable.

#### Scenario: A valid candidate is selected
- **GIVEN** a selected version has a staged V2 candidate matching the signed source
- **WHEN** the protected publisher prepares the registry update
- **THEN** the production archive and sidecars match the staged bytes
- **AND** the updated index binds the same archive SHA-256

#### Scenario: An invalid candidate is selected
- **WHEN** the selected archive, checksum, signature, or archive member set differs from the verified candidate
- **THEN** the publisher fails without preparing a registry PR

### Requirement: Dispatch defaults to registry-outdated bundles

An authorized production dispatch without a bundle list SHALL include bundles whose manifest versions are newer than the production registry baseline.

#### Scenario: Outdated bundle is added
- **WHEN** a dispatch has no bundle list and a manifest version is greater than its version in the production registry
- **THEN** the publisher includes the bundle in the candidate set

### Requirement: Publication uses the protected main registry baseline

The modules publish workflow SHALL compare bundle manifest versions against the checked-out protected main registry.

#### Scenario: Bundle at registry version is not republished
- **WHEN** a bundle manifest version matches the production registry version
- **THEN** the publisher skips that version

### Requirement: Registry PRs report bundle selection reasons

The automated registry publish PR SHALL record whether a bundle was explicitly requested or its manifest was newer than the production registry baseline.

#### Scenario: Workflow reports inclusion reasons
- **WHEN** the workflow prepares a registry PR
- **THEN** maintainers can see the reason for inclusion of each selected bundle

## REMOVED Requirements

### Requirement: Publish Workflow Must Include Registry-Outdated Bundles
**Reason**: Production publication no longer runs on push.
**Migration**: Dispatch on protected main to select registry-outdated bundles, or explicitly select bundles.

### Requirement: Version Comparison Must Use An Explicit Registry Baseline
**Reason**: Production publication now uses a single protected registry baseline.
**Migration**: Main dispatch compares against the checked-out main registry.

### Requirement: Automated Publish PR Must Report Why A Bundle Was Included
**Reason**: Manual publication removes the push diff selection reason.
**Migration**: Registry PRs report explicit selection or an outdated registry version.
