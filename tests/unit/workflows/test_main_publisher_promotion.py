from __future__ import annotations

from pathlib import Path

import yaml


WORKFLOWS = Path(__file__).resolve().parents[3] / ".github" / "workflows"
MAIN_CUTOVER_BASE = "209b4ed835187ea857d1fa847abdd351f6f6232a"
REVIEWED_KEY_COMMIT = "c8e5178f0bbe0a95df50cf711c14fd32d2a4bada"


def _workflow(name: str) -> dict:
    return yaml.safe_load((WORKFLOWS / f"{name}.yml").read_text(encoding="utf-8"))


def test_promotion_preserves_publication_approval_gates() -> None:
    workflow = _workflow("publish-modules")
    assert set(workflow[True]) == {"workflow_dispatch"}
    assert workflow[True]["workflow_dispatch"]["inputs"]["publish"]["default"] is False
    publisher = workflow["jobs"]["publish"]
    for guard in ("inputs.publish == true", "MODULE_PUBLICATION_ENABLED", "github.ref_protected", "refs/heads/main"):
        assert guard in publisher["if"]
    assert publisher["environment"] == "module-signing"


def test_reproduction_is_read_only_and_requires_protected_main_environment() -> None:
    workflow = _workflow("sign-modules")
    assert workflow["permissions"] == {"contents": "read"}
    assert set(workflow["jobs"]) == {"verify", "reproducibility"}
    assert workflow["jobs"]["verify"]["name"] == "Verify Module Signatures"
    reproduction = workflow["jobs"]["reproducibility"]
    assert reproduction["name"] == "Assert signing reproducibility"
    assert reproduction["environment"] == "module-signing"
    for guard in ("github.event_name == 'push'", "github.ref_protected", "refs/heads/main"):
        assert guard in reproduction["if"]
    assert "git push" not in str(reproduction)
    assert "git commit" not in str(reproduction)


def test_legacy_main_base_bootstraps_from_the_reviewed_v2_key() -> None:
    verifier = _workflow("pr-orchestrator")["jobs"]["verify-module-signatures"]
    step = next(
        step for step in verifier["steps"] if step.get("name") == "Verify bundled module signatures and version bumps"
    )
    assert MAIN_CUTOVER_BASE in step["run"]
    assert REVIEWED_KEY_COMMIT in step["run"]
    assert 'git show "$TRUSTED_KEY_COMMIT:ci/module-signing-public-next.pem"' in step["run"]
    assert "secrets." not in str(verifier)
