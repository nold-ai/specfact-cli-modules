## Why

Project users can find requirements with no outgoing evidence through Requirements coverage. They need a read-only way to distinguish requirements disconnected from the selected bundle's visible links from those linked by another requirement. The released Core traceability classifier already makes that distinction.

## What Changes

- Add an advisory `specfact project orphans --repo PATH --bundle NAME` report for one existing project bundle's normalized requirements.
- Use Core's requirements traceability analysis and preserve the meaning and behavior of Requirements coverage and validation.
- Report bundle selection, empty inputs and Core compatibility explicitly.

## Capabilities

- New `project-requirement-orphan-report` capability for one in-memory report.

## Impact

The Project bundle owns the grouped command and rendering. Core owns the input normalization and classification. Inputs are the existing local bundle and links supplied by its normalized requirements. The report writes to the console and needs no external provider.

The scope excludes architecture and other collectors, artifact index persistence, matrix export, external target resolution, shared review, signing and registry infrastructure. The broader traceability proposal retains its dependencies on Modules #164 and Core #240. The operator approved this requirements-only slice on 2 December 2026.

- Modules issue [#170](https://github.com/nold-ai/specfact-cli-modules/issues/170), parent [#161](https://github.com/nold-ai/specfact-cli-modules/issues/161).
- Released Core contract [#242](https://github.com/nold-ai/specfact-cli/issues/242), delivered by [#641](https://github.com/nold-ai/specfact-cli/pull/641).
- Broader work remains in [traceability-01-index-and-orphans](../traceability-01-index-and-orphans/proposal.md).
