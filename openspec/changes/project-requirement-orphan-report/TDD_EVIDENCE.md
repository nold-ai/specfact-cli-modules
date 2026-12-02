## Failing first

The requirements-only scope was approved on 2 December 2026. Strict OpenSpec validation passed before the regression was added. The existing Project implementation was identical to protected Modules dev `8cadabc7218afdc896dd068d04eabc06f327649e`.

```sh
hatch run python -m pytest -q -p no:cacheprovider \
  tests/unit/specfact_project/test_orphan_report.py::test_project_orphans_reports_only_disconnected_requirements \
  tests/unit/specfact_project/test_regenerate_command_contract.py \
  tests/unit/specfact_project/test_brownfield_feature_validation.py
```

| Environment | Result |
| --- | --- |
| Declared Core 0.55.4, Python 3.12.13, pytest 9.2.0 | One intended failure and two passing regenerate/snapshot controls. Only the two regenerate/snapshot controls ran in this invocation. |
| Paired Core dev `4ebf165da309f61342287b11d219834e37f4cea0`, Core 0.56.1, same Python and pytest | One intended failure and three passing controls. The normal dev dependency bootstrap used an isolated export of the exact paired commit. |
| Verified released Core 0.56.2 wheel, same Python and pytest | The same failure and three passing controls. The Core import resolved from the verified wheel installation. |

The fixture reached the real Project command router after storing normalized inputs in a local bundle. The command returned exit 2 with `Error: No such command 'orphans'.` The regression expects exit 0 and checks deterministic disconnected IDs, the incoming-linked control, uncollected external evidence, and unchanged project state.

Ruff check and formatting passed for the exact regression. Strict OpenSpec and Requirements planned-maturity validation passed. The Requirements test-authored maturity check reported `acceptance-missing`. The initial failing execution is recorded here. Passing-after evidence and the remaining planned controls belong to subsequent delivery.

## Supplemental controls

The approved Requirements mapping and its original regression remain unchanged. The additional execution controls map to the existing scenarios as follows.

| Scenario | Supplemental selector in `tests/unit/specfact_project/test_orphan_report_controls.py` |
| --- | --- |
| No normalized requirements are available | `test_project_orphans_explains_empty_requirements` |
| The report cannot run | `test_project_orphans_reports_invalid_bundle` and `test_project_orphans_on_older_core_preserves_other_project_commands` |

The operator approved Requirements mapping `sha256:9e2c57a7be12175942824b06c18da59fcee5691db8a2999167aea9043b502a71` on 2 December 2026. The approval was relayed to the dispatcher. The mapping sidecar and the mapped regression retain their original bytes.

## Failing first and passing after

The four orphan-report tests returned the expected missing-command failure before product edits. Regenerate, snapshot and brownfield controls passed in that run. After implementation, the same seven tests passed against verified released Core 0.56.2. The complete Project and Requirements unit suites passed all 193 tests against paired Core dev `4ebf165da309f61342287b11d219834e37f4cea0`. The tests use Python 3.12.13 and pytest 9.2.0.

```sh
hatch run python -m pytest -q -p no:cacheprovider \
  tests/unit/specfact_project tests/unit/specfact_requirements
openspec validate project-requirement-orphan-report --strict
hatch run check-command-overview
hatch run check-bundle-imports
```

Strict OpenSpec validation, Ruff, manifest validation and generated command reference checks passed. The narrowed type check reported three unused persona-export helpers, each reproduced on protected Modules dev.

The required bundle import check blocks delivery because `specfact_cli.traceability` is absent from the allowed Core imports. Core #242 documents this classifier as public. A scratch-only amendment verifies admission of that exact path for Project while keeping other bundles and submodules denied. Tracked import policy and native review rules retain the protected baseline. The worktree remains local pending the import policy decision and normal signed review.
