# TDD evidence

- Baseline: `3240420e7a03cd4ac55a32ba09501fc61c1af000`, 2026-12-01.
- Failing before workflow edits: `python -m pytest -q tests/unit/workflows/test_sign_modules_hardening.py` reported 5 failed and 8 passed. The registered workflow had neither the dispatch input nor the proof job.
- Passing after workflow edits: the same command reported 13 passed, including generated fixture keys for a valid key pair and rejected wrong-key and wrong-fingerprint cases. The fixture verifies proof cleanup for all three cases.
- `actionlint .github/workflows/sign-modules.yml` and `openspec validate restore-v2-signing-preflight --strict` passed.
- On Python 3.12.13, 126 workflow and signature tests and 28 contract tests passed. Strict verification passed for all seven module manifests. The staged requirements gate passed both active OpenSpec sources.
- The normal Darwin pre-commit code review stopped with `native_capsule_artifact_not_admitted:darwin-arm64-cp312`. The protected Dev baseline has an empty native artifact catalog. Its Darwin deferral requires changed capsule-candidate paths, which this change does not have.
- Hosted acceptance is pending. Dispatch the registered workflow on protected dev with the preflight enabled and confirm the named proof job succeeded at the intended commit.
- The independent hook selection test failed before the new route was implemented. The workflow tests pass with the selector enabled and reject a mutable image tag. ShellCheck and strict OpenSpec validation passed.
- The ordinary signed commit `78edb24a131073d4fd5be6ba80480b2c60e99c27` passed the new native route, all other hooks, 28 contract tests, and ggshield. Its staged tree was `543dc10a3b0f89bcc873627204eda42ec04ac95a`. The immutable Linux image ID was `sha256:3b66f250f707b37b3c63744134c9152d0e3019a42174eb9c78b8f64b31ee207f`. All ten independent review members completed with zero findings.
- The rebuilt image initially found Debian Python 3.11.2 before the pinned project Python. The Hatch acceptance test rejected it. The hook now puts the pinned 3.11.15 project interpreter directory on the runner path, matching hosted review setup.
