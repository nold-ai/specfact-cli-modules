---
layout: default
title: Generated SpecFact Module Command Overview
permalink: /reference/generated-module-command-overview/
exempt: true
exempt_reason: Generated command contract artifact.
---

# Generated SpecFact Module Command Overview

This file is generated from the current module command trees. Do not edit by hand.

| Command | Module | Install | Options | Subcommands | Context |
| --- | --- | --- | --- | --- | --- |
| `specfact backlog` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --install-completion, --show-completion; args: - | add, analyze-deps, auth, ceremony, daily, delta, diff, init-config, map-fields, promote, refine, sync, verify-readiness |  |
| `specfact backlog add` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --acceptance-criteria, --adapter, --body, --body-end-marker, --business-value, --check-dor, --custom-config, --description-format, --non-interactive, --parent, --priority, --project-id, --provider-field, --repo-path, --sprint, --story-points, --template, --title, --type; args: - | - |  |
| `specfact backlog analyze-deps` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --adapter, --custom-config, --json-export, --output, --project-id, --template; args: - | - |  |
| `specfact backlog auth` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | -; args: - | azure-devops, clear, github, status |  |
| `specfact backlog auth azure-devops` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --pat, --use-device-code; args: - | - |  |
| `specfact backlog auth clear` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --provider; args: - | - |  |
| `specfact backlog auth github` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --base-url, --client-id, --scopes; args: - | - |  |
| `specfact backlog auth status` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | -; args: - | - |  |
| `specfact backlog ceremony` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | -; args: - | flow, pi-summary, planning, refinement, standup |  |
| `specfact backlog ceremony flow` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --mode; args: ADAPTER (required) | - |  |
| `specfact backlog ceremony pi-summary` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --mode; args: ADAPTER (required) | - |  |
| `specfact backlog ceremony planning` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --mode; args: ADAPTER (required) | - |  |
| `specfact backlog ceremony refinement` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | -; args: ADAPTER (required) | - |  |
| `specfact backlog ceremony standup` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --mode; args: ADAPTER (required) | - |  |
| `specfact backlog daily` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --ado-org, --ado-project, --ado-team, --ado-token, --annotations, --assignee, --blockers, --blockers-first, --comments, --copilot-export, --first-comments, --first-issues, --github-token, --id, --interactive, --iteration, --labels, --last-comments, --last-issues, --limit, --mode, --no-show-unassigned, --patch, --post, --release, --repo-name, --repo-owner, --search, --show-unassigned, --sprint, --state, --suggest-next, --summarize, --summarize-to, --tags, --today, --unassigned-only, --yesterday; args: ADAPTER (required) | - |  |
| `specfact backlog delta` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | -; args: - | cost-estimate, impact, rollback-analysis, status |  |
| `specfact backlog delta cost-estimate` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --adapter, --baseline-file, --project-id, --template; args: - | - |  |
| `specfact backlog delta impact` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --adapter, --project-id, --template; args: ITEM_ID (required) | - |  |
| `specfact backlog delta rollback-analysis` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --adapter, --baseline-file, --project-id, --template; args: - | - |  |
| `specfact backlog delta status` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --adapter, --baseline-file, --project-id, --repo-name, --repo-owner, --since, --template; args: ADAPTER_ARG | - |  |
| `specfact backlog diff` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --adapter, --baseline-file, --project-id, --template; args: - | - |  |
| `specfact backlog init-config` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --force; args: - | - |  |
| `specfact backlog map-fields` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --ado-base-url, --ado-framework, --ado-org, --ado-project, --ado-token, --github-project-id, --github-project-v2-id, --github-type-field-id, --github-type-option, --non-interactive, --provider, --reset; args: - | - |  |
| `specfact backlog policy` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --install-completion, --show-completion; args: - | init, suggest, validate |  |
| `specfact backlog policy init` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --force, --repo, --template; args: - | - |  |
| `specfact backlog policy suggest` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --group-by-item, --limit, --repo, --rule, --snapshot; args: - | - |  |
| `specfact backlog policy validate` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --format, --group-by-item, --limit, --repo, --rule, --snapshot; args: - | - |  |
| `specfact backlog promote` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --adapter, --item-id, --project-id, --template, --to-status; args: - | - |  |
| `specfact backlog refine` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --ado-org, --ado-project, --ado-team, --ado-token, --assignee, --auto-accept-high-confidence, --auto-bundle, --bundle, --check-dor, --custom-field-mapping, --export-to-tmp, --first-comments, --first-issues, --framework, --github-token, --id, --ignore-refined, --import-from-tmp, --iteration, --labels, --last-comments, --last-issues, --limit, --no-ignore-refined, --no-preview, --openspec-comment, --persona, --preview, --release, --repo-name, --repo-owner, --search, --sprint, --state, --tags, --template, --tmp-file, --write; args: ADAPTER (required) | - |  |
| `specfact backlog sync` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --adapter, --baseline-file, --force-baseline-overwrite, --output-format, --project-id, --template; args: - | - |  |
| `specfact backlog verify-readiness` | nold-ai/specfact-backlog | `specfact module install nold-ai/specfact-backlog` | --adapter, --project-id, --target-items, --template; args: - | - |  |
| `specfact code` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | --install-completion, --show-completion; args: - | analyze, drift, import, repro, validate |  |
| `specfact code analyze` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | -; args: - | contracts |  |
| `specfact code analyze contracts` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | --bundle, --repo; args: - | - |  |
| `specfact code drift` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | -; args: - | detect |  |
| `specfact code drift detect` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | --format, --out, --repo; args: BUNDLE | - |  |
| `specfact code import` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | --confidence, --enrich-for-speckit, --enrichment, --entry-point, --exclude-tests, --force, --include-tests, --key-format, --no-enrich-for-speckit, --no-revalidate-features, --repo, --report, --revalidate-features, --shadow-only; args: BUNDLE | from-bridge, from-code |  |
| `specfact code import from-bridge` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | --adapter, --dry-run, --force, --out-branch, --repo, --report, --write; args: - | - |  |
| `specfact code import from-code` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | --confidence, --enrich-for-speckit, --enrichment, --entry-point, --exclude-tests, --force, --include-tests, --key-format, --no-enrich-for-speckit, --no-revalidate-features, --repo, --report, --revalidate-features, --shadow-only; args: BUNDLE | - |  |
| `specfact code repro` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | --async-checks, --budget, --crosshair-per-path-timeout, --crosshair-required, --fail-fast, --fix, --out, --repo, --sidecar, --sidecar-bundle, --verbose; args: - | setup |  |
| `specfact code repro setup` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | --install-crosshair, --repo; args: - | - |  |
| `specfact code review` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | --install-completion, --show-completion; args: - | ledger, rules, run, runtime |  |
| `specfact code review ledger` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | -; args: - | reset, status, update |  |
| `specfact code review ledger reset` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | --confirm; args: - | - |  |
| `specfact code review ledger status` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | -; args: - | - |  |
| `specfact code review ledger update` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | --from; args: - | - |  |
| `specfact code review rules` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | -; args: - | init, show, update |  |
| `specfact code review rules init` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | --ide; args: - | - |  |
| `specfact code review rules show` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | -; args: - | - |  |
| `specfact code review rules update` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | --ide; args: - | - |  |
| `specfact code review run` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | --base-ref, --bug-hunt, --enforcement, --exclude-tests, --fix, --focus, --head-ref, --include-noise, --include-tests, --instructions, --interactive, --json, --level, --mode, --no-tests, --out, --path, --pr-context-file, --preview-fixes, --project-config, --project-runtime, --requirements-evidence, --scope, --score-only, --suppress-noise, --with-mutation; args: FILES | - |  |
| `specfact code review runtime` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | -; args: - | inspect, prepare |  |
| `specfact code review runtime inspect` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | --json, --project-config; args: - | - |  |
| `specfact code review runtime prepare` | nold-ai/specfact-code-review | `specfact module install nold-ai/specfact-code-review` | --acquisition-url, --json, --offline, --project-config, --scope; args: - | - |  |
| `specfact code validate` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | -; args: - | sidecar |  |
| `specfact code validate sidecar` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | -; args: - | init, run |  |
| `specfact code validate sidecar init` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | -; args: BUNDLE_NAME (required), REPO_PATH (required) | - |  |
| `specfact code validate sidecar run` | nold-ai/specfact-codebase | `specfact module install nold-ai/specfact-codebase` | --no-run-crosshair, --no-run-specmatic, --run-crosshair, --run-specmatic; args: BUNDLE_NAME (required), REPO_PATH (required) | - |  |
| `specfact govern` | nold-ai/specfact-govern | `specfact module install nold-ai/specfact-govern` | --install-completion, --show-completion; args: - | enforce, patch |  |
| `specfact govern enforce` | nold-ai/specfact-govern | `specfact module install nold-ai/specfact-govern` | -; args: - | sdd, stage |  |
| `specfact govern enforce sdd` | nold-ai/specfact-govern | `specfact module install nold-ai/specfact-govern` | --no-interactive, --out, --output-format, --sdd; args: BUNDLE | - |  |
| `specfact govern enforce stage` | nold-ai/specfact-govern | `specfact module install nold-ai/specfact-govern` | --preset; args: - | - |  |
| `specfact govern patch` | nold-ai/specfact-govern | `specfact module install nold-ai/specfact-govern` | -; args: - | apply |  |
| `specfact govern patch apply` | nold-ai/specfact-govern | `specfact module install nold-ai/specfact-govern` | --dry-run, --write, --yes; args: PATCH_FILE (required) | - |  |
| `specfact project` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --install-completion, --show-completion; args: - | devops-flow, export, export-roadmap, health-check, import, init-personas, link-backlog, lock, locks, merge, orphans, regenerate, resolve-conflict, snapshot, sync, unlock, version |  |
| `specfact project devops-flow` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --action, --bundle, --no-interactive, --project-name, --repo, --stage, --verbose; args: - | - |  |
| `specfact project export` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --list-personas, --no-interactive, --out, --output, --output-dir, --persona, --repo, --stdout, --template; args: - | - |  |
| `specfact project export-roadmap` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --no-interactive, --output, --project-name, --repo; args: - | - |  |
| `specfact project health-check` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --no-interactive, --project-name, --repo, --verbose; args: - | - |  |
| `specfact project import` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --dry-run, --file, --input, --no-interactive, --persona, --repo; args: - | - |  |
| `specfact project init-personas` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --no-interactive, --persona, --repo; args: - | - |  |
| `specfact project link-backlog` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --adapter, --bundle, --no-interactive, --project-id, --project-name, --repo, --template; args: - | - |  |
| `specfact project lock` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --no-interactive, --persona, --repo, --section; args: - | - |  |
| `specfact project locks` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --no-interactive, --repo; args: - | - |  |
| `specfact project merge` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --base, --bundle, --no-interactive, --ours, --out, --output, --persona-ours, --persona-theirs, --repo, --strategy, --theirs; args: - | - |  |
| `specfact project orphans` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --repo; args: - | - |  |
| `specfact project regenerate` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --no-interactive, --project-name, --repo, --strict, --verbose; args: - | - |  |
| `specfact project resolve-conflict` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --no-interactive, --path, --persona, --repo, --resolution; args: - | - |  |
| `specfact project snapshot` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --no-interactive, --output, --project-name, --repo; args: - | - |  |
| `specfact project sync` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | -; args: - | bridge, intelligent, repository |  |
| `specfact project sync bridge` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --adapter, --add-progress-comment, --ado-base-url, --ado-org, --ado-project, --ado-token, --ado-work-item-type, --all, --backlog-ids, --backlog-ids-file, --bidirectional, --bundle, --change-ids, --code-repo, --ensure-compliance, --export-to-tmp, --external-base-path, --feature, --github-token, --import-from-tmp, --include-archived, --interactive, --interval, --mode, --no-add-progress-comment, --no-gh-cli, --no-include-archived, --no-sanitize, --no-track-code-changes, --no-update-existing, --overwrite, --repo, --repo-name, --repo-owner, --sanitize, --target-repo, --tmp-file, --track-code-changes, --update-existing, --use-gh-cli, --watch; args: - | - |  |
| `specfact project sync intelligent` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --code-to-spec, --repo, --spec-to-code, --tests, --watch; args: BUNDLE | - |  |
| `specfact project sync repository` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --confidence, --interval, --repo, --target, --watch; args: - | - |  |
| `specfact project unlock` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --no-interactive, --repo, --section; args: - | - |  |
| `specfact project version` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | -; args: - | bump, check, set |  |
| `specfact project version bump` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --repo, --type; args: - | - |  |
| `specfact project version check` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --repo; args: - | - |  |
| `specfact project version set` | nold-ai/specfact-project | `specfact module install nold-ai/specfact-project` | --bundle, --repo, --version; args: - | - |  |
| `specfact requirements` | nold-ai/specfact-requirements | `specfact module install nold-ai/specfact-requirements` | --install-completion, --show-completion; args: - | coverage, evidence, import, list, reconcile, validate |  |
| `specfact requirements coverage` | nold-ai/specfact-requirements | `specfact module install nold-ai/specfact-requirements` | --bundle, --format; args: - | - |  |
| `specfact requirements evidence` | nold-ai/specfact-requirements | `specfact module install nold-ai/specfact-requirements` | --base-ref, --output, --plan-output, --repo-root, --required-maturity, --review-evidence, --staged, --summary; args: - | - |  |
| `specfact requirements import` | nold-ai/specfact-requirements | `specfact module install nold-ai/specfact-requirements` | --bundle, --format, --from-file, --from-openspec, --from-speckit; args: SOURCE_PATH | - |  |
| `specfact requirements list` | nold-ai/specfact-requirements | `specfact module install nold-ai/specfact-requirements` | --bundle, --format, --show-coverage; args: - | - |  |
| `specfact requirements reconcile` | nold-ai/specfact-requirements | `specfact module install nold-ai/specfact-requirements` | --junit, --legacy-tdd-evidence, --output, --plan, --prior-red-proof, --run-stage, --source-ref, --summary; args: - | - |  |
| `specfact requirements validate` | nold-ai/specfact-requirements | `specfact module install nold-ai/specfact-requirements` | --bundle, --format, --profile; args: - | - |  |
| `specfact spec` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --install-completion, --show-completion; args: - | backward-compat, generate-tests, mock, validate |  |
| `specfact spec backward-compat` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | -; args: OLD_SPEC (required), NEW_SPEC (required) | - |  |
| `specfact spec contract` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --install-completion, --show-completion; args: - | coverage, init, serve, test, validate, verify |  |
| `specfact spec contract coverage` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --no-interactive, --repo; args: - | - |  |
| `specfact spec contract init` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --feature, --force, --no-interactive, --repo, --title, --version; args: - | - |  |
| `specfact spec contract serve` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --examples, --feature, --no-interactive, --port, --repo, --strict; args: - | - |  |
| `specfact spec contract test` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --feature, --no-interactive, --out, --output, --repo; args: - | - |  |
| `specfact spec contract validate` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --feature, --no-interactive, --repo; args: - | - |  |
| `specfact spec contract verify` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --feature, --no-interactive, --port, --repo, --skip-mock; args: - | - |  |
| `specfact spec generate` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --install-completion, --show-completion; args: - | contracts, contracts-apply, contracts-prompt, fix-prompt, test-prompt |  |
| `specfact spec generate contracts` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --no-interactive, --plan, --repo, --sdd; args: - | - |  |
| `specfact spec generate contracts-apply` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --dry-run, --original, --yes; args: ENHANCED_FILE (required) | - |  |
| `specfact spec generate contracts-prompt` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --apply, --bundle, --no-interactive, --output; args: FILE | - |  |
| `specfact spec generate fix-prompt` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --no-interactive, --output, --top; args: GAP_ID | - |  |
| `specfact spec generate test-prompt` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --no-interactive, --output, --type; args: FILE | - |  |
| `specfact spec generate-tests` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --force, --out, --output; args: SPEC_PATH | - |  |
| `specfact spec mock` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --examples, --no-interactive, --port, --spec, --strict; args: - | - |  |
| `specfact spec sdd` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --install-completion, --show-completion; args: - | constitution, list |  |
| `specfact spec sdd constitution` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | -; args: - | bootstrap, enrich, validate |  |
| `specfact spec sdd constitution bootstrap` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --out, --overwrite, --repo; args: - | - |  |
| `specfact spec sdd constitution enrich` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --constitution, --repo; args: - | - |  |
| `specfact spec sdd constitution validate` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --constitution; args: - | - |  |
| `specfact spec sdd list` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --repo; args: - | - |  |
| `specfact spec validate` | nold-ai/specfact-spec | `specfact module install nold-ai/specfact-spec` | --bundle, --force, --no-interactive, --previous; args: SPEC_PATH | - |  |
