from __future__ import annotations

import subprocess
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]


def test_local_hook_selects_explicit_independent_native_review() -> None:
    script = (REPO_ROOT / "scripts/pre-commit-quality-checks.sh").read_text(encoding="utf-8")
    gate = script.split("run_code_review_gate() {", 1)[1]
    gate = gate.split("run_requirements_evidence_gate() {", 1)[0]
    assert "SPECFACT_CODE_REVIEW_NATIVE_IMAGE" in gate
    assert "scripts/pre_commit_native_review.sh" in gate
    assert "scripts/pre_commit_code_review.py" in gate


def test_local_native_review_rejects_a_mutable_image_tag() -> None:
    result = subprocess.run(
        ["bash", str(REPO_ROOT / "scripts/pre_commit_native_review.sh"), "reviewer:latest"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "requires a provisioned local image ID" in result.stderr
