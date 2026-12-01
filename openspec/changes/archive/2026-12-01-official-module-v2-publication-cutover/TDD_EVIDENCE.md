# Verification evidence

Base: Modules `fb9c622713a7e608e89bdeaa67df47d372731528`. The branch, workflow, and candidate artifact checks ran in the Modules worktree. No publication workflow was dispatched.

## Before implementation

`hatch run python -m pytest -q tests/unit/workflows/test_publish_modules_workflow.py` failed six tests and passed seven on the pinned base. The legacy workflow included the push trigger, generated different bytes for the valid candidate, and accepted missing and changed archives, an extra tar member, and a bad signature sidecar by rebuilding.

The separate `-k version-conflict` probe failed on the pinned base. The old workflow returned success for a registry entry already using different bytes at the reviewed version.

## After implementation

- The focused workflow, selection, baseline, CLI precheck, and registry sync tests passed, with 26 tests on Python 3.15.2.
- The publication step accepted the valid candidate and preserved its exact archive, checksum, and signature bytes. It rejected a missing archive, changed archive digest, extra tar member, bad sidecar signature, and conflicting registry bytes.
- The publication step's member and sidecar checks accepted all three staged production candidates. The verified archive bytes and inventory matched the original qualification outputs byte for byte.
- Explicit replacement-key, required-signature, filesystem payload, and version checks verified all seven package manifests.
- Actionlint, Ruff on the changed test file, repository type checks, manifest checks, bundle import checks, strict OpenSpec validation, and `git diff --check` passed. The index, published artifact directories, and package files matched the pinned base.
- The required independent review and hosted checks are tracked in task 1.5.

| Module | Version | Archive SHA-256 |
| --- | --- | --- |
| Project | 0.41.34 | `4f704bff1647f3322fa5a712132b092d58e84b4548ecc97648e21e1934cf225f` |
| Code Review | 0.51.4 | `8f77ee457ca720baba00c53fd1955cc616e14d6db244535a4968f287be033333` |
| Codebase | 0.42.4 | `426d09d2452c37e3af7b1e8ea5d58e4879e5a5144175aacdf55e085c2ee438ce` |

## Production boundary

The verified `main` ref `209b4ed835187ea857d1fa847abdd351f6f6232a` has no conflicting Code Review candidate archive. The pinned `dev` ref contains different Code Review 0.51.4 bytes with SHA-256 `9e4486dc6fd1921594ae35a89f929aefe4f75874d024de9d58e3306a88a26316`. Follow the selective protected main sequence in the [publishing guide](../../../docs/authoring/publishing-modules.md). GitHub reported that the existing `module-signing` environment requires reviewer approval and allows main under its branch policy.
