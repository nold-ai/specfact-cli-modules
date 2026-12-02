## ADDED Requirements

### Requirement: Project reports disconnected normalized requirements

The Project CLI SHALL report requirement identities classified as disconnected by Core for one selected local project bundle. Output SHALL identify the bundle, remain deterministic and advisory, and limit its claim to supplied normalized inputs. The command SHALL leave project and index state untouched.

#### Scenario: An incoming link connects a requirement

- **GIVEN** a selected bundle contains disconnected requirements, a requirement with only an incoming link, and a declared external link
- **WHEN** the user runs `specfact project orphans --repo PATH --bundle NAME`
- **THEN** the report names the bundle and lists only its disconnected requirement IDs in stable order
- **AND** it preserves bundle bytes and does not create an index
- **AND** it leaves external target availability unevaluated

#### Scenario: No normalized requirements are available

- **GIVEN** a valid selected bundle contains no normalized requirement records
- **WHEN** the user requests its orphan report
- **THEN** the command explains that there are no normalized inputs to inspect

#### Scenario: The report cannot run

- **WHEN** the selected bundle cannot be loaded or Core lacks the required traceability API
- **THEN** the report command exits nonzero with an actionable diagnostic
- **AND** other Project commands remain available
