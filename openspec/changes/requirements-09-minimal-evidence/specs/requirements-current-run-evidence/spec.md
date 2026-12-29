## ADDED Requirements

### Requirement: Current Execution Is the Lean Default

Requirements SHALL default to current reconciliation of supplied plan and JUnit without retained RED, frozen mapping approvals or seals. Current execution and chronology SHALL be separate claims. Reconciliation SHALL NOT run Git, pytest or network operations. Required selected cases SHALL pass ordinarily without xfail metadata. XFAIL, XPASS and empty `wasxfail` markers SHALL remain non-passing. Existing test output SHALL preserve this distinction without requiring an evidence-only rerun.

#### Scenario: Fresh current results pass without history

- **GIVEN** every canonical selected acceptance test occurs exactly once and passes ordinarily without expected-failure metadata, and execution metadata matches the submitted current plan and source identities
- **WHEN** current reconciliation runs without historical artifacts
- **THEN** current execution passes and chronology remains not evaluated
- **AND** no full correctness or complete coverage claim is inferred.

#### Scenario: Required acceptance output is incomplete

- **GIVEN** required output is missing, malformed or empty, or a selected outcome is missing, duplicated, failed, errored or skipped
- **WHEN** current reconciliation runs
- **THEN** acceptance proof remains non-passing with actionable diagnostics
- **AND** parser and resource bounds remain enforced.

#### Scenario: Expected failure unexpectedly passes

- **GIVEN** a selected case reports XPASS or a passed outcome with `wasxfail`/xfail metadata, including an empty marker
- **WHEN** current reconciliation runs under either strict or non-strict expected-failure configuration
- **THEN** selected acceptance proof remains non-passing, even if the overall test command exits zero.

### Requirement: Passing Results Are Bound to the Current Request

Reconciliation SHALL match current metadata to plan identity and digest, exact canonical selectors, source revision/tree and execution environment. For supplied scenario associations, execution evidence SHALL carry the matching current mapping digest. JUnit SHALL carry canonical `specfact.selector` identities. Missing, ambiguous or mismatched bindings are non-passing even when tests pass. Core SHALL authenticate protected execution provenance. Local metadata alone SHALL NOT grant CI authority.

#### Scenario: Passing selectors belong to another plan or source

- **GIVEN** passing JUnit selectors but a different plan digest, source revision/tree, environment or supplied mapping digest
- **WHEN** reconciliation compares execution metadata with the current request
- **THEN** current execution remains non-passing with the mismatched identity identified
- **AND** matching test names cannot substitute for the required binding.
- **AND** the checks SHALL use the submitted current inputs without requiring frozen development mappings or history.

#### Scenario: Canonical identity or binding is missing

- **GIVEN** passing outcomes without required execution metadata or canonical selector identity
- **WHEN** current reconciliation runs
- **THEN** observations may remain diagnostic context but cannot establish a passing current-execution claim.
- **AND** display names or class names alone SHALL NOT prove a selected result.

### Requirement: Optional Associations Preserve Honest Coverage

Scenario associations SHALL be optional for ordinary test-result context. Supplied associations SHALL be validated exactly; absent associations SHALL report requirement coverage as not evaluated. Ordinary suite skips SHALL remain visible separately from required selected acceptance results.

#### Scenario: No scenario mapping is provided

- **GIVEN** valid current test output without scenario associations
- **WHEN** the report is generated
- **THEN** observed test outcomes remain available as context
- **AND** requirement coverage is not claimed complete or proven.

### Requirement: Versioned Claims Retain Legacy Meaning

Schema v3 SHALL separate `current_execution` from `red_green_chronology`. Explicit legacy v2 and red/final callers SHALL retain their original stricter meanings. Malformed v3 SHALL NOT fall back to legacy parsing.

#### Scenario: Explicit historical proof lacks required RED

- **GIVEN** an explicit legacy final-stage request without required historical evidence
- **WHEN** reconciliation runs
- **THEN** it remains non-passing rather than being accepted as current-only evidence.

#### Scenario: Invalid v3 is supplied

- **GIVEN** a v3 report with missing or invalid required fields
- **WHEN** a consumer validates the report
- **THEN** it rejects the report rather than interpreting it as v2.

### Requirement: Context Does Not Override Independent Authority

Reports SHALL retain supplied source and runner/environment context without making local declarations authoritative for protected CI. Code Review SHALL consume current-run context without rewriting its own verdict.

#### Scenario: Current tests pass but review fails

- **GIVEN** passing current execution and an independent failing Code Review outcome
- **WHEN** the report is consumed
- **THEN** Code Review retains its failing outcome
- **AND** the supplied source identity alone establishes no protected CI trust.

### Requirement: Workflow State Is Not Delivery Evidence

Ordinary current-run consumers SHALL remain usable without prior local workflow receipts or session phases. Workflow execution SHALL remain separate from Requirements reconciliation and SHALL preserve independent producer outcomes. Local progress SHALL NOT establish historical proof or protected CI authority.

#### Scenario: A harness starts in a fresh checkout

- **GIVEN** current required validation inputs and no local turn receipt
- **WHEN** ordinary verification or current reconciliation is requested
- **THEN** the missing session history does not block the operation
- **AND** only current identity-matching producer outputs determine their respective claims.

#### Scenario: A local receipt declares success over a failing producer

- **GIVEN** a local workflow receipt marked successful and a required failed or unknown producer result
- **WHEN** ordinary delivery evaluates current evidence
- **THEN** the producer remains non-passing and local state cannot override it or grant CI authority.

### Requirement: Acceptance Uniqueness Is Per Selected Execution Unit

Each required unit SHALL match its complete expected canonical selector set exactly once per selector, keyed by candidate, environment/matrix lane, logical suite/shard and designated job attempt. Core SHALL select current units and attempts from trusted workflow metadata. Ambiguous selection, duplicates and fallback to older passing attempts SHALL NOT satisfy acceptance. Module comparison SHALL perform no Git, test or network operations. Local declarations alone SHALL NOT establish CI authority.

#### Scenario: A selector runs in two required matrix environments

- **GIVEN** one ordinary passing outcome for a selected selector in each of two distinct required execution units
- **WHEN** current results are reconciled
- **THEN** the matrix outcomes are evaluated separately rather than rejected as one duplicated global test
- **AND** every required unit must satisfy its own expected selection.

#### Scenario: A newer designated attempt has not passed

- **GIVEN** an older passing attempt and a newer designated attempt that is pending, failed, cancelled or missing
- **WHEN** current delivery selects results
- **THEN** it does not select the older pass or merge attempts into a passing result.

#### Scenario: A selector appears twice inside one selected unit

- **GIVEN** two outcomes for one canonical selected selector in the same execution unit
- **WHEN** reconciliation evaluates acceptance
- **THEN** the duplicate is rejected even when both outcomes say passed.

#### Scenario: Different producers name the same unit differently

- **GIVEN** current plan and output metadata disagree on an ordered execution-unit field, or substitute a job display name for its canonical identifier
- **WHEN** modules compares the supplied unit with the unit selected by core
- **THEN** reconciliation remains non-passing rather than inferring equality from matching test names.
- **AND** for all units, the shared identity SHALL be a compact UTF-8 JSON array in this fixed order: `[candidate_binding, environment_binding, matrix_lane, suite_or_shard, provider, run_id, run_attempt, job_id]`.
- **AND** the first two fields SHALL retain existing report/plan identity values and types. The other six SHALL be strings. The tuple SHALL NOT replace existing binding checks.
- **AND** matrix lane and suite/shard SHALL use stable configured identifiers. Display names SHALL NOT substitute, and an absent matrix lane SHALL be the empty string.
- **AND** GitHub units SHALL use `github-actions` and canonical decimal strings from trusted metadata for run ID, attempt and actual job execution ID. Reruns SHALL retain distinct attempt and job identities.
- **AND** local units SHALL use provider `local`, the current invocation ID, attempt `1` and the selected command’s configured job ID, without claiming CI authority.
- **AND** Core and Modules SHALL compare exact ordered parsed values independent of JSON whitespace. Existing bindings and execution metadata suffice without a new hash, registry, receipt, extra execution or approval protocol.

#### Scenario: Canonical unit metadata is incomplete

- **GIVEN** an execution-unit array with a missing or extra field, an invalid binding type or a non-string value in one of the remaining six slots
- **WHEN** current results are parsed
- **THEN** the malformed identity is rejected without selecting a passing artifact by fallback.
- **AND** any missing or ambiguous required identity SHALL remain non-passing.
