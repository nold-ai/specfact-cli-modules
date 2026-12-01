from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[3]
BASE = "209b4ed835187ea857d1fa847abdd351f6f6232a"
REVIEWED_DEV = "3240420e7a03cd4ac55a32ba09501fc61c1af000"
PAIRED_CORE = "4ebf165da309f61342287b11d219834e37f4cea0"
RELEASED_REVIEWER_SHA = "dca4ffc795c54835d437f005c50613b5b42cb401d6937261b4508a92c5fd67b7"


def _job(workflow: str, job: str) -> dict:
    return yaml.safe_load((ROOT / ".github/workflows" / f"{workflow}.yml").read_text())["jobs"][job]


@pytest.mark.parametrize(
    ("workflow", "job"),
    [
        ("native-pr-review", "independent-review"),
        ("native-hatch-acceptance", "native-hatch"),
        ("native-review-scope", "native-scope"),
    ],
)
def test_native_job_restricts_executing_candidate_code(workflow: str, job: str) -> None:
    condition = _job(workflow, job)["if"]
    assert "github.event.pull_request.head.repo.full_name == github.repository" in condition
    assert "github.event.pull_request.base.repo.full_name == github.repository" in condition
    assert "github.ref_protected" in condition
    assert "refs/heads/main" in condition
    assert "refs/heads/dev" in condition


@pytest.mark.parametrize("result", ["failure", "cancelled", "skipped"])
def test_quality_rejects_nonpassing_native_prerequisites(result: str) -> None:
    quality = _job("pr-orchestrator", "quality")
    for prerequisite in ("native-review", "native-hatch", "native-scope"):
        assert prerequisite in quality["needs"]
        expression = f"${{{{ needs.{prerequisite}.result }}}}"
        step = next(step for step in quality["steps"] if expression in step.get("env", {}).values())
        name = next(name for name, value in step["env"].items() if value == expression)
        execution = subprocess.run(["bash", "-c", step["run"]], env={name: result}, check=False, capture_output=True)
        assert execution.returncode == 1, (execution.stdout, execution.stderr)


def test_independent_reviewer_uses_protected_release_bytes_and_paired_core() -> None:
    reviewer = _job("native-pr-review", "independent-review")
    steps = "\n".join(step.get("run", "") for step in reviewer["steps"])
    assert BASE in steps
    assert REVIEWED_REVIEWER_ARCHIVE in steps
    assert RELEASED_REVIEWER_SHA in steps
    assert "--version 0.51.2" in steps
    assert "env -i" in steps
    assert PAIRED_CORE in steps
    assert "secrets." not in str(reviewer)


REVIEWED_REVIEWER_ARCHIVE = "specfact-code-review-0.51.2.tar.gz"


def _tree_entries(ref: str) -> dict[str, list[str]]:
    result = subprocess.check_output(["git", "ls-tree", "-r", ref], cwd=ROOT, text=True)
    return {
        name: [mode, oid]
        for row in result.splitlines()
        for metadata, name in [row.split("\t", 1)]
        for mode, _, oid in [metadata.split()]
    }


def test_main_freeze_reconciles_exact_recorded_blobs() -> None:
    policy_path = ROOT / "openspec/native-review-policy.json"
    policy = json.loads(policy_path.read_bytes())
    assert policy["freeze_ref"] == "23967ee8dc22545935427cd737b418e5b21198e5"
    sources = policy["protected_main_reconciliation"]
    assert sources["base_ref"] == BASE
    assert sources["reviewed_dev_ref"] == REVIEWED_DEV
    main, reviewed = _tree_entries(BASE), _tree_entries(REVIEWED_DEV)
    for name in sources["main_paths"]:
        assert policy["baseline_files"][name] == main[name]
    for name in sources["reviewed_dev_paths"]:
        assert policy["baseline_files"][name] == reviewed[name]
    proof = sources["host_proof"]
    assert reviewed[proof["path"]] == ["100644", proof["reviewed_dev_blob"]]
    actual = subprocess.check_output(["git", "hash-object", proof["path"]], cwd=ROOT, text=True).strip()
    assert policy["baseline_files"][proof["path"]] == ["100644", actual]
    assert proof["protected_main_blob"] == actual
    controller = (ROOT / "scripts/check_native_review_scope.py").read_text()
    assert hashlib.sha256(policy_path.read_bytes()).hexdigest() in controller


def test_main_freeze_binds_exact_authorized_code_review_runtime() -> None:
    policy = json.loads((ROOT / "openspec/native-review-policy.json").read_bytes())
    proof = policy["protected_main_reconciliation"]["code_review_runtime"]
    assert proof["reviewed_candidate_ref"] == "e9edacde86f02a99e69a8a89ab7de835bd12f2e7"
    assert proof["version"] == "0.51.5"
    runtime = "packages/specfact-code-review/src/specfact_code_review/run/native_project_runtime.py"
    assert proof["path"] == runtime
    reviewed = _tree_entries(proof["reviewed_candidate_ref"])
    assert reviewed[runtime] == ["100644", proof["previous_blob"]]
    actual = subprocess.check_output(["git", "hash-object", runtime], cwd=ROOT, text=True).strip()
    assert proof["successor_blob"] == actual
    assert policy["baseline_files"][runtime] == ["100644", actual]


def test_main_freeze_binds_exact_historical_projection_fixture() -> None:
    policy = json.loads((ROOT / "openspec/native-review-policy.json").read_bytes())
    proof = policy["protected_main_reconciliation"]["capsule_projection_fixture"]
    fixture = "tests/unit/test_capsule_review_projection.py"
    assert proof["path"] == fixture
    assert _tree_entries(BASE)[fixture] == ["100644", proof["previous_main_blob"]]
    assert _tree_entries(REVIEWED_DEV)[fixture] == ["100644", proof["reviewed_dev_blob"]]
    actual = subprocess.check_output(["git", "hash-object", fixture], cwd=ROOT, text=True).strip()
    assert proof["protected_main_blob"] == actual
    assert policy["baseline_files"][fixture] == ["100644", actual]


def test_future_registry_index_cannot_change_independent_reviewer(tmp_path: Path) -> None:
    checkout = tmp_path / "checkout"
    subprocess.run(["git", "clone", "--quiet", "--shared", "--no-checkout", str(ROOT), str(checkout)], check=True)
    current_index = checkout / "registry/index.json"
    current_index.parent.mkdir()
    current_index.write_text(
        json.dumps({"modules": [{"id": "nold-ai/specfact-code-review", "latest_version": "0.51.4"}]})
    )
    step = next(
        step
        for step in _job("native-pr-review", "independent-review")["steps"]
        if step.get("name") == "Install independent signed reviewer"
    )
    source = step["run"].split("registry_commit=", 1)[1].split('cd "$trusted"', 1)[0]
    trusted = tmp_path / "trusted"
    trusted.mkdir()
    result = subprocess.run(
        ["bash", "-c", "set -euo pipefail\n" + 'trusted="$1"\n' + "registry_commit=" + source, "mirror", str(trusted)],
        cwd=checkout,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, (result.stdout, result.stderr)
    registry = trusted / "historical-registry/registry"
    mirror = json.loads((registry / "index.json").read_bytes())["modules"]
    reviewer = next(module for module in mirror if module["id"] == "nold-ai/specfact-code-review")
    assert reviewer["latest_version"] == "0.51.2"
    assert hashlib.sha256((registry / reviewer["download_url"]).read_bytes()).hexdigest() == RELEASED_REVIEWER_SHA
