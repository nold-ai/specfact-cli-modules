from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[3]


def test_local_hook_selects_explicit_independent_native_review() -> None:
    script = (REPO_ROOT / "scripts/pre-commit-quality-checks.sh").read_text(encoding="utf-8")
    gate = script.split("run_code_review_gate() {", 1)[1]
    gate = gate.split("run_requirements_evidence_gate() {", 1)[0]
    assert "SPECFACT_CODE_REVIEW_NATIVE_IMAGE" in gate
    assert "scripts/pre_commit_native_review.sh" in gate
    assert "scripts/pre_commit_code_review.py" in gate


def test_local_native_review_rejects_a_mutable_image_tag(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    result = subprocess.run(
        ["bash", str(REPO_ROOT / "scripts/pre_commit_native_review.sh"), "reviewer:latest"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "requires a provisioned local image ID" in result.stderr


@pytest.mark.parametrize(
    ("registered", "message"),
    [("", "register the review image"), ("sha256:" + "2" * 64, "differs from local Git registration")],
)
def test_native_review_requires_host_image_registration(tmp_path: Path, registered: str, message: str) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    if registered:
        subprocess.run(["git", "config", "--local", "specfact.nativeReviewImage", registered], cwd=tmp_path, check=True)
    result = subprocess.run(
        ["bash", str(REPO_ROOT / "scripts/pre_commit_native_review.sh"), "sha256:" + "1" * 64],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert message in result.stderr


@pytest.mark.parametrize("filename", ["pytest.log", "receipt.json", "retained"])
def test_container_output_symlink_never_reaches_host_file(tmp_path: Path, filename: str) -> None:
    output = tmp_path / "output"
    output.mkdir()
    sentinel = tmp_path / "sentinel.txt"
    sentinel_text = "innocuous-host-sentinel"
    sentinel.write_text(sentinel_text)
    receipt = output / "receipt.json"
    if filename != "receipt.json":
        receipt.write_text('{"head":"head","merge_base":"base","status":"PASS","policy_report":{}}')
    if filename == "retained":
        reports = tmp_path / ".specfact/reports"
        reports.mkdir(parents=True)
        (reports / "native-pre-commit-review.json").symlink_to(sentinel)
    else:
        (output / filename).symlink_to(sentinel)
    result = subprocess.run(
        ["python3", str(REPO_ROOT / "scripts/pre_commit_native_receipt.py"), str(output), "head", "base", "1"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    expected = "Invalid retained review destination" if filename == "retained" else f"Invalid review output: {filename}"
    assert expected in result.stderr
    assert sentinel_text not in result.stdout + result.stderr
    assert sentinel.read_text() == sentinel_text


@pytest.mark.parametrize("mode", ["full", "shadow"])
def test_explicit_enforcement_modes_keep_existing_gate(tmp_path: Path, mode: str) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(
        ["git", "config", "--local", "specfact.nativeReviewImage", "sha256:" + "1" * 64],
        cwd=tmp_path,
        check=True,
    )
    script = (REPO_ROOT / "scripts/pre-commit-quality-checks.sh").read_text().rsplit('main "$@"', 1)[0]
    recipe = (
        script
        + """
hatch() { printf '%s\\n' "$*"; }
staged_review_gate_files() { printf '%s\\n' 'tests/unit/workflows/test_native_pre_commit_hook.py'; }
run_code_review_gate
"""
    )
    result = subprocess.run(
        ["bash", "-c", recipe],
        cwd=tmp_path,
        env={"PATH": os.environ["PATH"], "SPECFACT_CODE_REVIEW_ENFORCEMENT": mode},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "run python scripts/pre_commit_code_review.py" in result.stdout


@pytest.mark.parametrize("protocol", ["http", "https", "ftp", "no", "all"])
def test_native_runner_overrides_docker_proxy_defaults(protocol: str) -> None:
    script = (REPO_ROOT / "scripts/pre_commit_native_review.sh").read_text()
    cleared = next(line for line in script.splitlines() if line.strip().startswith("unset HTTP_PROXY ")).split()[1:]
    for variable in (f"{protocol}_proxy", f"{protocol.upper()}_PROXY"):
        assert f"--env {variable}=" in script
        assert variable in cleared


def test_runbook_keeps_registered_image_when_build_fails(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    desired_image = "sha256:" + "1" * 64
    key = "specfact.nativeReviewImage"
    subprocess.run(["git", "config", "--local", key, desired_image], cwd=tmp_path, check=True)
    docs = (REPO_ROOT / "docs/authoring/module-signing.md").read_text()
    section = docs.split("#### Provision an independent local review image", 1)[1]
    command = section.split("```bash\n", 1)[1].split("```", 1)[0]
    fixture = """
git() {
  case "$1" in
    rev-parse|show) printf '%s\\n' fixture ;;
    *) command git "$@" ;;
  esac
}
docker() { return 7; }
"""
    result = subprocess.run(
        ["bash", "-c", fixture + command], cwd=tmp_path, capture_output=True, text=True, check=False
    )
    assert result.returncode == 7
    registered = subprocess.check_output(["git", "config", "--local", "--get", key], cwd=tmp_path, text=True)
    assert registered.strip() == desired_image
