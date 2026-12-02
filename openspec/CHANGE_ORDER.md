# OpenSpec Change Order

## Trusted local review reset (2026-10-16)

The owner approved a hard cut from capsule/sandbox review to trusted local project-aware execution. This delivery creates planning artifacts and aligns GitHub work only. No runtime, workflow, signature or published-support change is established here. This section supersedes older capsule implementation ordering below.

| Order | Change | Issue | Direct implementation blockers |
| --- | --- | --- | --- |
| 1 | [code-review-17-project-runtime-bootstrap](changes/code-review-17-project-runtime-bootstrap/proposal.md) | [modules #513](https://github.com/nold-ai/specfact-cli-modules/issues/513) | None. |
| 2 | [code-review-18-project-standards-and-checks](changes/code-review-18-project-standards-and-checks/proposal.md) | [modules #514](https://github.com/nold-ai/specfact-cli-modules/issues/514) | #513. |
| 3 | [code-review-19-local-report-and-cutover](changes/code-review-19-local-report-and-cutover/proposal.md) | [modules #515](https://github.com/nold-ai/specfact-cli-modules/issues/515) | #513 and #514. |
| 4 | code-review-local-report-adoption | [core #769](https://github.com/nold-ai/specfact-cli/issues/769) | modules #515. |
| 5 | [code-review-20-external-installation-acceptance](changes/code-review-20-external-installation-acceptance/proposal.md) | [modules #516](https://github.com/nold-ai/specfact-cli-modules/issues/516) | #515 and core #769. |

[The canonical design](changes/code-review-17-project-runtime-bootstrap/design.md) records the confirmed trust model, interface sketch, alternatives, independent architecture judgment and installed acceptance matrix. [GitHub alignment](changes/code-review-17-project-runtime-bootstrap/GITHUB_ALIGNMENT.md) records predecessor dispositions. All implementation tasks in the five new changes remain unchecked.

Capsule delivery #460, optional Apple signing #488, Windows capsule #495 and baseline capsule prerequisite #512 are superseded, together with the #509 -> #510 -> #506 repair/release queue. Historical signed releases and delivered fixes are preserved. The native/portable-reviewer proposals retain evidence but authorize no remaining capsule implementation. Never-delivered #488/#495 proposals move to non-canonical abandoned history without spec promotion. Closed #416/#459/#466/#472/#473 remain historical and are not reopened or archived by this planning delivery.

Keep #480 open until native explicit-test selection is proved in #514. Preserve independent module signing/security #511. C15 modules #417 is In Progress and retains its owner, status, acceptance and current blockers; this reset adds only a compatibility coordination note. Protected core #680 and C15 core #679 remain separate contracts. Local schema 2.0 evidence cannot satisfy their existing capsule/protected assumptions automatically.

Optional preflight #431/#432/#434, requirement context #491 and architecture #164/#230 may later consume the shared project context and local reports. They do not block the local review release or acquire its runtime ownership. Preserve their separate prerequisite graphs. Recheck ownership, current releases and dependency metadata at implementation start.

This document is the modules-side source of truth for active OpenSpec work. It
must be read together with the core repo change order in `nold-ai/specfact-cli`.

## Agentic SDLC adjustments (2026-10-04)

The owner-approved [delivery roadmap](AGENTIC_SDLC_ROADMAP.md) adds bounded compatibility, optional decision-context, ecosystem and calibration stories. It preserves the lean release chain and keeps context-bound assurance opt-in. This section supersedes stale status/dependency wording below. Modules #481 is **In Progress**, with takeover authorized; follow-up fetched issues are Todo. Runtime work is not completed by this planning update. Core #742 tracking is live, but its proposal is not on the fetched core dev base.

| Order | Owning work | Delivery and dependency boundary |
|---|---|---|
| 1 | Modules [#481](https://github.com/nold-ai/specfact-cli-modules/issues/481) / core [#740](https://github.com/nold-ai/specfact-cli/issues/740) | Pure current-run reconciliation, then core protected execution/rollout. No context, graph, seal or telemetry prerequisite. |
| 2 | Core [#749](https://github.com/nold-ai/specfact-cli/issues/749) / modules [#490](https://github.com/nold-ai/specfact-cli-modules/issues/490) | Pinned upstream profiles: shared core contract before module consumption; does not block ordinary lean delivery. |
| 3 | Core [#750](https://github.com/nold-ai/specfact-cli/issues/750) / modules [#491](https://github.com/nold-ai/specfact-cli-modules/issues/491) | Optional context and separate digest: shared core contract before module consumption; does not block ordinary lean delivery. |
| 4 | Modules [#483](https://github.com/nold-ai/specfact-cli-modules/issues/483) / core [#742](https://github.com/nold-ai/specfact-cli/issues/742) | Signed #481 -> signed #483 -> core runtime adoption. Context-bound integration is optional; standalone adapter/projection development is independent. |
| 5 | Modules [#492](https://github.com/nold-ai/specfact-cli-modules/issues/492) | Thin Spec Kit invocation extension, GitHub Action/summary and located SARIF projection. Native JSON is authoritative. Hook import compatibility waits for the exact supported extension profile; full workflow use waits for released #483. |
| 6 | Modules [#164](https://github.com/nold-ai/specfact-cli-modules/issues/164) / core [#240](https://github.com/nold-ai/specfact-cli/issues/240), then modules [#230](https://github.com/nold-ai/specfact-cli-modules/issues/230) / core [#524](https://github.com/nold-ai/specfact-cli/issues/524) | Approved inputs first; one real usage cycle precedes Import Linter evidence. No duplicate graph engine or architecture authoring. |
| 7 | Core [#682](https://github.com/nold-ai/specfact-cli/issues/682) / modules [#431](https://github.com/nold-ai/specfact-cli-modules/issues/431), core [#684](https://github.com/nold-ai/specfact-cli/issues/684) / modules [#434](https://github.com/nold-ai/specfact-cli-modules/issues/434) | Optional context binding and affected obligations. Preserve the context-free optional assurance chain; selected context binding alone waits for its contracts. Share #483 budgets. |
| 8 | Modules [#169](https://github.com/nold-ai/specfact-cli-modules/issues/169) / core [#247](https://github.com/nold-ai/specfact-cli/issues/247); modules [#493](https://github.com/nold-ai/specfact-cli-modules/issues/493) | Optional Statement v1/SCAI v0.3 export and a separate exploratory pilot. No new signer/store or analytics platform; #170/#171 remain later consumers. |

## PR #524 CI transition authorization (2026-10-25)

The maintainer explicitly authorized the native CI/security transition before merging #524 after previously deferring it. `code-review-native-pr-ci-transition` owns only required repository CI and its local Darwin deferral counterpart. Preserve the complete signed independent analyzer profile, native targeted tests/coverage, the full quality matrix, module signatures and exact-head evidence. Retire the obsolete prerequisite only through this verified replacement. Do not repair capsule runtime, tools, admission or diagnostics.

The customer runtime delivery order remains 17 → 18 → 19 → paired core → 20. This CI exception does not adopt the public native reviewer, publish a release, complete change 17, or grant protected pr_range/core #680/C15 assurance. Source and workflow changes remain unaccepted for merge until all required native gates pass.

## Risk-first workflow amendment (2026-10-08)

Extend the existing paired `workflow-01-turn-orchestration` stories, modules [#483](https://github.com/nold-ai/specfact-cli-modules/issues/483) and core [#742](https://github.com/nold-ai/specfact-cli/issues/742), preserving the owner-approved 2026-10-04 optional-context, producer trust/basis, structured-pytest identity and shared-budget amendment. Modules owns reusable guidance/runtime; core owns wrappers/projection. Deliver skills/projection -> deterministic verification -> bounded repair -> opt-in PR automation. Skills do not activate unavailable runtime commands. The signed modules #481 -> #483 -> core #742 runtime prerequisites remain; independent projection proceeds separately. Modules #483 also retains its existing blocking relationship to core #492.

Use one or two early critical-assumption probes, evidence-based finding triage and compact one-writer repair handoffs within existing gates/budgets. No default panel, pstack installation, ledger, new interfaces or policy cutover is added. Review the initial skills/projection investment after two engineer-days. Bounded trials await the next subsequently authorized nontrivial change per repository; measurements reuse available records and do not establish causal savings. Planning creation completes no implementation/trial task and does not archive either change.

## Bounded turn workflow (2026-09-20)

`workflow-01-turn-orchestration` pairs [core #742](https://github.com/nold-ai/specfact-cli/issues/742) with [modules #483](https://github.com/nold-ai/specfact-cli-modules/issues/483). Both are planning/Todo. Core owns repository check-only adoption and canonical wrapper projection; modules owns the reusable runtime, producer adapters, local progress and bounded loops.

Native release dependencies: modules #481 -> modules #483 -> core #742 runtime adoption. Repository projection and standalone adapter development can proceed independently. R09 #740 retains its own policy cutover; C15-specific consumption retains its own signed policy readiness. Optional preflight, full-chain graph, parked findings taxonomy and generic #251/#253 installation are related, not blanket prerequisites. No workflow receipt becomes mandatory historical delivery evidence or protected CI authority.

Delivery slices: projection -> signed deterministic pre-validation/verification -> bounded local repair -> opt-in local PR automation. Verification preserves source/index contents and independent gate outcomes. Implementation uses effective governance or an explicit owner-authorized exception. Publish through normal reviewed integration and the canonical signed release path before stable downstream adoption.

## Minimal-evidence rescope (2026-09-20)

The paired `requirements-09-minimal-evidence` owns the default policy correction:
[core #740](https://github.com/nold-ai/specfact-cli/issues/740) and [modules #481](https://github.com/nold-ai/specfact-cli-modules/issues/481). Implementation order is signed modules
current-run contract -> core adoption/pilot -> coordinated organization/repository
cutover. Existing corrected R07 is superseded planning, not an additional prerequisite.
R08 remains abandoned. Runtime and branch rules have not changed in this planning update.

Optional preflight keeps core #682 -> modules #431, then core #683 after both
modules #431 and independently delivered C14 #680 -> modules #432 -> core #684/modules #434.
Remove default dependencies C14 #680 <- #431, C15 #417 <- #432, generic skills
core #251 <- #434, and native execution #460 <- #434. Optional adapters #433 require
both #434 and core #253 explicitly. C14/C15 retain their actual producer, layout,
policy/profile/exception and release prerequisites. No full-chain graph or preflight
release blocks the new MEB stories. This section supersedes contradictory historical
ordering prose below; individual affected proposals carry the same scope amendment.

Core #680/#679 and modules #417 were recovered from uncommitted planning-only feature worktrees into local `dev` and the R09 planning worktrees on 2026-09-20. Remote integration remains pending. All three remain planned; no implementation was imported. Modules C14 #416 shipped and is closed, but its existing proposal remains unarchived on dev; it is distinct from core C14 adoption #680.

## Status Snapshot

| Bucket | Count | Location |
|---|---:|---|
| **Active-tree entries** | 36 | [`openspec/changes/`](changes/) |
| **Parking-lot entries** | 16 | [`openspec/parking-lot/`](parking-lot/) |
| **Archived** | 50 | [`openspec/changes/archive/`](changes/archive/) |
| **Abandoned history** | 3 | [`openspec/history/abandoned/`](history/abandoned/) |

`openspec list` reflects all 36 direct active-tree entries (verified 2026-10-16). The closed R08
proposal is retained under non-canonical abandoned history, outside
`openspec/changes/` and its completed-change archive; no unimplemented delta
entered canonical specifications. Completed changes still use native OpenSpec
archival. Parking-lot changes are preserved for later customer pull but are not
implementation-ready.

## Abandoned Planning History Without Specification Promotion

| Change | GitHub issue | Historical status |
|---|---|---|
| [`requirements-08-bounded-red-green-proof`](history/abandoned/2026-08-30-requirements-08-bounded-red-green-proof/) | [#414](https://github.com/nold-ai/specfact-cli-modules/issues/414) | Closed Not Planned on 2026-08-27; never implemented; retained outside the completed-change archive; canonical specs unchanged |
| [`code-review-macos-developer-id-distribution`](history/abandoned/2026-10-16-code-review-macos-developer-id-distribution/) | [#488](https://github.com/nold-ai/specfact-cli-modules/issues/488) | Superseded on 2026-10-16; optional Apple capsule distribution was never delivered; no specification promotion |
| [`code-review-windows-native-platform-execution`](history/abandoned/2026-10-16-code-review-windows-native-platform-execution/) | [#495](https://github.com/nold-ai/specfact-cli-modules/issues/495) | Superseded on 2026-10-16; Windows capsule capability was never delivered; local Windows acceptance belongs to #516 |

This non-canonical history is not an OpenSpec archive and is not implementation
authority. Completed work must use `openspec archive` so implemented deltas are
validated and promoted normally.

## Product Thesis

The modules repo should make SpecFact feel like **the validation and AI-bloat
defense tool**. The flagship runtime path is `specfact code review run`,
AI-bloat detection, simplification guidance, cleanup forecasts, remediation
handoff, sidecar/codebase hardening, docs guardrails, and deterministic evidence.

Backlog, Scrum, Kanban, SAFe, ceremony, enterprise, FinOps, and knowledge work
stay parked unless they directly improve validation evidence for a real user.
Spec Kit, OpenSpec, backlog systems, ADRs, specs, contracts, tests, and code are
upstream inputs to validation, not workflows this repo should replace.

## Recently Archived Validation Work

The following active changes were already complete or tied to closed GitHub
issues and are now archived:

| Change | Archive status |
|---|---|
| `tester-module-cli-reliability` | archived 2026-06-06 |
| `project-runtime-01-safe-artifact-write-policy` | archived 2026-06-06 |
| `prompt-command-contract-validation` | archived 2026-06-06 |
| `project-02-plan-root-command-fix` | archived 2026-06-06 |
| `marketplace-07-pr-auto-sign-updates` | archived 2026-06-06 |
| `docs-15-code-review-validation-guardrails` | archived 2026-06-06 |
| `codebase-import-runtime-hardening` | archived 2026-06-06 |
| `code-review-ai-bloat-detection` | archived 2026-06-06 |
| `code-review-11-simplification-feedback-loop` | archived 2026-06-06 |
| `code-review-12-guided-simplification-enforcement` | archived 2026-06-06 |
| `code-review-13-cleanup-forecast-agent-handoff` | archived 2026-06-06 |
| `module-scope-02-preserve-user-installs` | archived 2026-08-30 after #454 merged to `dev` |

These archived specs are now the shipped basis for the flagship demo: run review,
produce JSON evidence, identify AI-bloat findings, hand remediation packets to an
AI IDE, rerun, and compare improved evidence.

## Historical portable capsule runtime

| Change | Issue | Status | Dependencies |
|---|---|---|---|
| `code-review-16-portable-project-runtime` | [#473](https://github.com/nold-ai/specfact-cli-modules/issues/473) | Implementation authorized 2026-09-14; automatic customer runtime preparation and external corpus | No open prerequisites; blocks #472; #466/#459/#175 are baseline context |

## Customer Capsule Corrective Track

| Change | GitHub issue | Positioning | Dependencies |
|---|---|---|---|
| `code-review-capsule-customer-execution` | [#466](https://github.com/nold-ai/specfact-cli-modules/issues/466) | Closed completed; implementation #467, registry publication #468 and main release #469 merged. Retained for reconciliation and native archival, not continuing implementation. | Shipped baseline for core [#680](https://github.com/nold-ai/specfact-cli/issues/680); completed #416/#459 are baseline context |

This bounded bugfix is independent of completed C14 bookkeeping and native-platform
issue #460. Reproduction, candidate repair and dogfooding merged through PR #467; canonical
registry publication merged through #468. Live readback on 2026-09-20 confirms
main release PR #469 merged on 2026-09-13 and #466 closed as completed that day.
The remaining local artifacts require reconciliation and native archival; they
do not authorize more implementation or signal concurrent work. Historical
release evidence and immutable artifacts remain preserved.

## Completed-Issue Reconciliation

The following local artifacts remain in the active tree solely for reconciliation
and finalization. Their closed GitHub issues are not implementation authority.

| Order | Change folder | GitHub # | Positioning | Blocked by |
|---:|---|---|---|---|
| 1 | `code-review-14-scope-truth-and-differential-enforcement` | [#416](https://github.com/nold-ai/specfact-cli-modules/issues/416) | Closed completed; reconcile outstanding local bookkeeping before native archival. No further C14 implementation scope is authorized. | none |
| 2 | `code-review-installed-payload-layout` | [#459](https://github.com/nold-ai/specfact-cli-modules/issues/459) | Closed completed on 2026-09-07; implementation #462 merged and 0.49.77 published through #463. Retained for evidence reconciliation and native archival; shipped baseline for core #680 and native #460. | none |

The immutable C14 compatibility smoke establishes core 0.55.1 as the minimum: lightweight tag `v0.55.1`, full commit `b1e517e60e669eaba15a18ecfa83ef5a9df65276`, and full tree `47984be5434d7ae65ed6908bf525a32053290337`. Runtime metadata therefore uses `>=0.55.1,<1.0.0`: the ceiling is required because recursive installation includes Codebase and Requirements modules whose current manifests reject core 1.x. Current paired-core validation exercises compatible versions above the minimum; a routine compatible core update within the dependency graph does not require a module metadata release. Remove the ceiling only after widening and validating the required dependency graph. This correction supersedes C14's exact-only admission wording without changing its frozen provenance identities or historical evidence.

C14 behavior was first delivered and published as module 0.49.46 by merged PRs
[#418](https://github.com/nold-ai/specfact-cli-modules/pull/418) and
[#419](https://github.com/nold-ai/specfact-cli-modules/pull/419). The bounded
compatibility correction was delivered and published as 0.49.61 by
[#444](https://github.com/nold-ai/specfact-cli-modules/pull/444) and
[#445](https://github.com/nold-ai/specfact-cli-modules/pull/445). Promotion
review remediation and its immutable publication then produced 0.49.75 through
[#448](https://github.com/nold-ai/specfact-cli-modules/pull/448) and
[#449](https://github.com/nold-ai/specfact-cli-modules/pull/449). These release
identities remain distinct historical evidence; later patches do not rewrite
the earlier artifacts or records. Issue [#416](https://github.com/nold-ai/specfact-cli-modules/issues/416)
is closed as completed as of 2026-08-31. Its still-active local proposal contains
unfinished bookkeeping and must be reconciled before it is treated as an
implementation authority; it does not authorize additional C14 scope.

Implementation must stay independent from Requirements replay work. The two changes may share evidence vocabulary only through the future governance schema; neither may silently define the other's verdict.

## Recently Archived Release-Safety Work

This bounded corrective change is independent of C14 and merged to `dev` before
the C14 release promotion. Alert-specific evidence remains in private GitHub
Security records under the repository security policy.

| Order | Change folder | GitHub # | Positioning | Blocked by |
|---:|---|---|---|---|
| 1 | `archive/2026-08-23-ci-01-workflow-dispatch-core-ref-trust` | [#422](https://github.com/nold-ai/specfact-cli-modules/pull/422) | Shipped and archived: preserve paired feature-branch validation for non-manual events while restricting manual paired-core execution to literal `main` or `dev` refs | ancestry sync PR [#421](https://github.com/nold-ai/specfact-cli-modules/pull/421) |

## Superseded native capsule history

Historical record, retired on 2026-10-16 (Europe/Berlin). Revisions dated
2026-09-30, 2026-10-02 and 2026-10-04 formerly proposed macOS ARM64 first,
project-driven preparation, optional Apple distribution trust and a deferred
Windows capsule backend. Those proposals no longer authorize implementation or
capsule publication.

Physical-host startup, private-control and sealed-analyzer fixture checkpoints
were partial native evidence rather than production delivery or supported-matrix
approval. Their receipts remain in the owning proposal. Published releases and
delivered fixes retain their historical evidence.

| Historical change | Issue | Disposition on 2026-10-16 |
|---|---|---|
| `code-review-native-platform-execution` | [#460](https://github.com/nold-ai/specfact-cli-modules/issues/460) | Remaining capsule delivery scope closed Not Planned; partially delivered lineage and evidence preserved. |
| `code-review-macos-developer-id-distribution` | [#488](https://github.com/nold-ai/specfact-cli-modules/issues/488) | Never delivered; closed Not Planned and retained in non-canonical abandoned history. |
| `code-review-windows-native-platform-execution` | [#495](https://github.com/nold-ai/specfact-cli-modules/issues/495) | Never delivered; closed Not Planned and retained in non-canonical abandoned history. |

The trusted local reset at the start of this document owns replacement sequencing.
Windows local acceptance belongs to #516. Core #679/modules #417 retain their
separate C15 ownership, prerequisites and acceptance. Current independent security,
quality and signing gates remain in force until explicitly replaced through
reviewed implementation; this historical section grants no release authority.

## C15 lineage and active-owner coordination

The 2026-10-16 live project status for #417 is In Progress; preserve its active owner. The following dated record is historical. `code-review-15-signal-calibrated-blocking-gate` / #417 was recovered into local dev from its proposal-only feature worktree; it remains planned and retains the real C14/profile/policy/exception prerequisites. Remote integration remains pending. Modules C14 #416 shipped but its existing proposal remains unarchived.

## Lean current-run delivery

`requirements-09-minimal-evidence` / #481 supersedes the R07 correction and publishes the signed current-run contract before core #740 adopts it. Optional preflight and the full validation graph do not block delivery.

R07 is retained for historical/canonical-spec reconciliation only. Its former
implementation queue is superseded; it is not an active delivery item. R09 owns
replacement implementation and the later disposition of mixed shipped and
unimplemented R07 artifacts without promoting obsolete deltas.

## Active Tracks

### Track A0 - Governance Maintenance

| Order | Change folder | GitHub # | Positioning | Blocked by |
|---:|---|---|---|---|
| 1 | `governance-05-hierarchy-cache-freshness` | [#457](https://github.com/nold-ai/specfact-cli-modules/issues/457) | Renew successful cache-sync freshness metadata without rewriting unchanged hierarchy content | none |

### Track A - Validation Runtime Spine

| Order | Change folder | GitHub # | Positioning | Blocked by |
|---:|---|---|---|---|
| 1 | `policy-02-packs-and-modes` | [#158](https://github.com/nold-ai/specfact-cli-modules/issues/158) | Validation severity, rollout modes, and policy-pack execution | core profile/policy semantics |
| 2 | `governance-01-evidence-output` | [#169](https://github.com/nold-ai/specfact-cli-modules/issues/169) | Runtime evidence emitters for JSON/CI/AI handoff | core `governance-01` |
| 3 | `governance-02-exception-management` | [#167](https://github.com/nold-ai/specfact-cli-modules/issues/167) | Runtime exception handling and waiver evidence | governance-01, policy-02 |
| 4 | `project-requirement-orphan-report` | [#170](https://github.com/nold-ai/specfact-cli-modules/issues/170) | Approved read-only Project report over normalized requirements | Released Core [#242](https://github.com/nold-ai/specfact-cli/issues/242) |
| Parked | `traceability-01-index-and-orphans` | [#170](https://github.com/nold-ai/specfact-cli-modules/issues/170) | Broader cross-layer traceability, persistence and export | Modules [#164](https://github.com/nold-ai/specfact-cli-modules/issues/164), Core [#240](https://github.com/nold-ai/specfact-cli/issues/240), validation input contracts |
| 5 | `validation-02-full-chain-engine` | [#171](https://github.com/nold-ai/specfact-cli-modules/issues/171) | Validation evidence graph runtime, not lifecycle orchestration | governance-01, traceability-01 |

### Track A2 - Deterministic Pre-Implementation Assurance

This track consumes core-owned assurance interfaces and keeps executable
validators, CLI/workflow behavior, publication, and adapters in modules. The
canonical module skill is the single workflow source; generated instructions
and adapters reference it without duplicating Python checks.

| Order | Change folder | GitHub # | Positioning | Blocked by |
|---:|---|---|---|---|
| 1 | `preflight-02-assurance-runtime` | [#431](https://github.com/nold-ai/specfact-cli-modules/issues/431) | Unpublished runtime, Python validators, CLI/rendering/persistence, and canonical bundled `specfact-preflight` workflow | core contract [#682](https://github.com/nold-ai/specfact-cli/issues/682) |
| 2 | `preflight-03-dogfood-hardening-and-release` | [#432](https://github.com/nold-ai/specfact-cli-modules/issues/432) | Evidence-backed hardening, bounded compatibility proof, signing, and stable publication | modules #431; core C14 dogfood/readiness [#683](https://github.com/nold-ai/specfact-cli/issues/683) |
| 3 | `preflight-05-implementation-conformance` | [#434](https://github.com/nold-ai/specfact-cli-modules/issues/434) | Worktree/index checkpoints, final range conformance, C14/Requirements/review evidence reuse, seal-aware pre-commit, bounded agent handoff, and signed publication | modules #432; paired core implementation-assurance contract [#684](https://github.com/nold-ai/specfact-cli/issues/684) |
| 4 | `preflight-04-harness-adapters` | [#433](https://github.com/nold-ai/specfact-cli-modules/issues/433) | Later thin Codex plugin, ECC companion, and hatch3r pack; no duplicate validators | exact signed #434 module identity plus preflight and implementation-check workflow identities/digests; core generated instructions [#253](https://github.com/nold-ai/specfact-cli/issues/253) |

### Track B - Upstream Context Adapters

| Order | Change folder | GitHub # | Positioning | Blocked by |
|---:|---|---|---|---|
| 1 | `requirements-02-module-commands` | [#165](https://github.com/nold-ai/specfact-cli-modules/issues/165) | Import/normalize requirement context for evidence (shipped via PR #326, archived 2026-07-13) | core requirements input model |
| 2 | `openspec-01-intent-trace` | [#168](https://github.com/nold-ai/specfact-cli-modules/issues/168) | Import-first OpenSpec and Spec Kit requirement evidence runtime with gate surfacing (rescoped 2026-07-13) | requirements-02 runtime; core nold-ai/specfact-cli#350 contracts |
| 3 | `requirements-04-upstream-source-readiness` | [#346](https://github.com/nold-ai/specfact-cli-modules/issues/346) | Reject incomplete or policy-invalid native OpenSpec and Spec Kit sources before requirement evidence persistence | core [#648](https://github.com/nold-ai/specfact-cli/issues/648) |
| 4 | `requirements-05-dogfood-evidence-gate` | [#352](https://github.com/nold-ai/specfact-cli-modules/issues/352) | CI evidence adapter that reports green/red requirement-source validity and traceability evidence; not test-execution proof | requirements-04 shipped; existing Requirements runtime |
| 5 | `requirements-06-evidence-enforcement` | [#361](https://github.com/nold-ai/specfact-cli-modules/issues/361) | Reusable Requirements evidence command plus staged pre-commit enforcement and CI parity | [#352](https://github.com/nold-ai/specfact-cli-modules/issues/352); paired core [#657](https://github.com/nold-ai/specfact-cli/issues/657) |
| 6 | `requirements-09-minimal-evidence` | [#481](https://github.com/nold-ai/specfact-cli-modules/issues/481) | Current-run reconciliation with separate chronology; signed module before core #740 adoption | shipped core interfaces; no optional preflight dependency |
| 8 | `architecture-01-solution-layer` | [#164](https://github.com/nold-ai/specfact-cli-modules/issues/164) | Architecture-boundary validation input | core architecture-boundary contracts |
| 9 | `sync-01-unified-kernel` | [#157](https://github.com/nold-ai/specfact-cli-modules/issues/157) | Preview/apply safety only where validation adapters need it | project/runtime safety specs |
| Parked | `requirements-03-backlog-sync` | [#166](https://github.com/nold-ai/specfact-cli-modules/issues/166) | Read-first backlog drift evidence; no write-back critical path. Deprioritized 2026-07-13 behind openspec-01 | requirements-02, sync-01 |
| Gated | `architecture-02-module-well-architected` | [#230](https://github.com/nold-ai/specfact-cli-modules/issues/230) | Architecture-boundary review findings | architecture-01 shipped plus one usage cycle |

### Track C - Supporting Docs

| Order | Change folder | GitHub # | Positioning | Blocked by |
|---:|---|---|---|---|
| 1 | `docs-16-core-accountability-sync` | [#339](https://github.com/nold-ai/specfact-cli-modules/issues/339) | Fail-closed reciprocal core-documentation accountability and generated module-command freshness | core #643 shipped |
| 2 | `docs-14-module-release-history` | [#124](https://github.com/nold-ai/specfact-cli-modules/issues/124) | Release-history documentation for shipped modules | docs-13, publish workflow |

## Modify Queue Before Implementation

| Change | Required adjustment |
|---|---|
| `validation-02-full-chain-engine` | Rewrite runtime language around validation evidence graph outputs. Do not implement upstream requirements-to-code lifecycle orchestration. |
| `traceability-01-index-and-orphans` | Keep artifact drift, orphan, and linkage evidence. Drop ceremony/dashboard positioning. |
| `requirements-02-module-commands` | Drop requirement authoring as a flagship workflow. Keep import, normalization, validation, and coverage inspection. |
| `requirements-03-backlog-sync` | Keep read-first drift evidence. Write-back remains preview-only and outside the validation critical path. |
| `requirements-04-upstream-source-readiness` | Keep source readiness core-owned; reject incomplete native sources atomically and do not require the OpenSpec CLI outside explicit or strict/enterprise policy. |
| `architecture-01-solution-layer` | Keep architecture-boundary input and validation hooks. Drop architecture generation. |
| `openspec-01-intent-trace` | Done 2026-07-13: rescoped to import-first runtime for native OpenSpec/Spec Kit artifacts with deterministic gate surfacing. |
| `architecture-02-module-well-architected` | Keep gated until architecture-01 ships and is used for one complete cycle. |
| `sync-01-unified-kernel` | Keep only as safety infrastructure for validation/context adapters. |

## Parked By This Repositioning

Moved to [`openspec/parking-lot/`](parking-lot/) because they expand upstream
ceremony rather than validation evidence:

- `backlog-scrum-02-sprint-planning`
- `backlog-scrum-03-story-complexity`
- `backlog-scrum-04-definition-of-done`
- `backlog-kanban-01-flow-metrics`
- `backlog-safe-01-pi-planning`
- `backlog-safe-02-risk-rollups`
- `ceremony-02-requirements-aware-output`

## Implementation Waves

### Optional Preflight Assurance Sequence

1. Core contract [#682](https://github.com/nold-ai/specfact-cli/issues/682).
2. Unpublished modules runtime [#431](https://github.com/nold-ai/specfact-cli-modules/issues/431).
3. Independently delivered core C14 adoption [#680](https://github.com/nold-ai/specfact-cli/issues/680), without a preflight prerequisite.
4. Core C14 dogfood/readiness [#683](https://github.com/nold-ai/specfact-cli/issues/683).
5. Evidence-backed modules hardening and stable publication [#432](https://github.com/nold-ai/specfact-cli-modules/issues/432).
6. Core implementation-assurance contracts [#684](https://github.com/nold-ai/specfact-cli/issues/684).
7. Modules checkpoint/conformance runtime, dogfood, signing, and publication [#434](https://github.com/nold-ai/specfact-cli-modules/issues/434).
8. Optional adapters #433 consume both signed #434 and independently delivered core #253. Generic #251 -> #253 and C15 #417 -> core #679 do not wait for #432/#434.

Modules C15 #417 keeps its existing policy and exception blockers (#158,
core #248, and modules #167) and protected C14 adoption. Optional preflight
release is not a C15 prerequisite. Every implementation change starts in a
dedicated issue-linked worktree and session.

### Wave 1 - Cleanup and Scope Alignment

- Accept and implement `code-review-14-scope-truth-and-differential-enforcement` before making changed-range assurance claims.
- Archive completed/closed changes.
- Park upstream ceremony expansions.
- Update active proposals and wiki mirrors to validation positioning.
- Recheck GitHub Project metadata with a token that has project-field access.
- Required blocking gate: review all paired public change artifacts in
  `nold-ai/specfact-cli` before scoped implementation or shared
  workflow-semantic changes proceed.

### Wave 2 - Validation Evidence Runtime

- `policy-02-packs-and-modes`
- `governance-01-evidence-output`
- `governance-02-exception-management`
- `project-requirement-orphan-report` (approved requirements-only Project report)
- `traceability-01-index-and-orphans` (parked behind Modules #164 and Core #240)
- `validation-02-full-chain-engine`

### Wave 3 - Context Adapters

- `requirements-02-module-commands`
- `openspec-01-intent-trace` (pulled forward 2026-07-13, import-first rescope)
- `requirements-04-upstream-source-readiness` (blocked on paired core source-readiness contract)
- `requirements-05-dogfood-evidence-gate`
- `requirements-06-evidence-enforcement` (after requirements-05 archival/release evidence)
- `requirements-09-minimal-evidence` (signed current-run correction before core #740 adoption)
- abandoned-history `requirements-08-bounded-red-green-proof` is superseded and non-canonical; no replay implementation or specification promotion occurred
- `architecture-01-solution-layer`
- `sync-01-unified-kernel`
- `requirements-03-backlog-sync` (parked 2026-07-13)

### Wave 4 - Gated Extensions

- `docs-16-core-accountability-sync`
- `architecture-02-module-well-architected`
- `docs-14-module-release-history`
- `preflight-05-implementation-conformance` after stable #432 and core #684
- `preflight-04-harness-adapters` after signed #434, core #251, and core #253

## Parent Issues And Epic Framing

| Issue | Desired framing |
|---|---|
| [#162](https://github.com/nold-ai/specfact-cli-modules/issues/162) | Flagship specfact code / AI-bloat defense epic |
| [#163](https://github.com/nold-ai/specfact-cli-modules/issues/163) | Validation evidence and governance runtime |
| [#161](https://github.com/nold-ai/specfact-cli-modules/issues/161) | Context adapters for validation evidence |

Project-board metadata was not available with the current token in the core
review, so final issue governance must recheck project fields before scoped
implementation starts.

## Archive Policy

After a change ships and merges, run `openspec archive <change-id>` from the repo
root. Do not manually move completed changes into `openspec/changes/archive/`.
Parking-lot moves are allowed for paused proposals that are explicitly not active
scope. Abandoned, never-implemented proposals may be retained only under
`openspec/history/abandoned/`, whose records are non-canonical and never imply
specification promotion or implementation authority.
