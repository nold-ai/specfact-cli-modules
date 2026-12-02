from __future__ import annotations

import base64
import hashlib
import json
import os
import subprocess
from pathlib import Path

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[3]
OLD_BASE = "8cadabc7218afdc896dd068d04eabc06f327649e"
REPO = "nold-ai/specfact-cli-modules"
WORKFLOW = ".github/workflows/native-pr-review.yml"
CONTROLLER = "scripts/native_pr_review.py"


@pytest.fixture(autouse=True)
def record_selector(request):
    request.node.user_properties.append(("specfact.selector", request.node.nodeid))


def _git(repo, *args, data=None):
    return subprocess.check_output(["git", "-C", str(repo), *args], input=data, text=True).strip()


@pytest.fixture
def binding_fixture(tmp_path):
    repo = tmp_path / "checkout"
    _git(ROOT, "clone", "-q", "--shared", "--no-checkout", str(ROOT), str(repo))
    _git(repo, "read-tree", OLD_BASE)
    old_tree = _git(repo, "write-tree")
    for path in (CONTROLLER, WORKFLOW):
        destination = repo / path
        destination.parent.mkdir(exist_ok=True, parents=True)
        destination.write_bytes((ROOT / path).read_bytes())
        _git(repo, "add", "--", path)
    repair_tree = _git(repo, "write-tree")
    identity = ("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false")
    repair = _git(repo, *identity, "commit-tree", repair_tree, "-p", OLD_BASE, data="fixture repair\n")
    historical = _git(repo, *identity, "commit-tree", old_tree, "-p", OLD_BASE, data="fixture historical\n")
    runner = tmp_path / "runner"
    (runner / "native-independent-review/output").mkdir(parents=True)
    return repo, runner, historical, repair


def _pull_request(head, base, head_ref, historical, repair, fault):
    source = {
        "ref": "bugfix/elsewhere" if fault == "other-branch" else head_ref,
        "repo": {"full_name": "elsewhere/fork" if fault == "fork" else REPO},
        "sha": repair if fault == "candidate" else head,
    }
    target = {"ref": "dev", "repo": {"full_name": REPO}, "sha": historical if fault == "old-controller" else base}
    return {"head": source, "base": target}


def _bootstrap_grant(repo, head, base, tree, repair, fault):
    controller = b"unapproved controller" if fault == "bad-bytes" else (ROOT / CONTROLLER).read_bytes()
    return json.dumps(
        {
            "base": base,
            "head": head,
            "tree": "f" * 40 if fault == "bad-grant" else tree,
            "workflow_blob": _git(repo, "rev-parse", f"{repair}:{WORKFLOW}"),
            "controller": base64.b64encode(controller).decode(),
        }
    )


def _selector_environment(event_file, runner, pull_request, scenario):
    source, target = pull_request["head"], pull_request["base"]
    head, history, repair = scenario["head"], scenario["history"], scenario["repair"]
    push, fault, grant = scenario["push"], scenario["fault"], scenario["grant"]
    return os.environ | {
        "GITHUB_EVENT_NAME": "push" if push else "pull_request",
        "GITHUB_REF": "refs/heads/dev",
        "GITHUB_REF_PROTECTED": "false" if fault == "unprotected" else "true",
        "GITHUB_SHA": head,
        "CHECKED_EVENT_HEAD": source["sha"],
        "CHECKED_EVENT_BASE": history if fault == "event" else target["sha"],
        "CHECKED_PR_HEAD_REPO": source["repo"]["full_name"],
        "CHECKED_PR_BASE_REPO": target["repo"]["full_name"],
        "CHECKED_PR_HEAD_REF": source["ref"],
        "CHECKED_PR_BASE_REF": target["ref"],
        "NATIVE_REVIEW_HEAD": repair if fault == "subject" else head,
        "NATIVE_REVIEW_BASE": OLD_BASE,
        "GITHUB_EVENT_PATH": str(event_file),
        "GITHUB_REPOSITORY": REPO,
        "GITHUB_WORKFLOW_SHA": history if fault == "other-workflow" else repair,
        "RUNNER_TEMP": str(runner),
        "CONTROLLER_BOOTSTRAP": grant,
    }


def _selection(binding_fixture, tmp_path, *, bootstrap=False, push=False, fault=""):
    repo, runner, historical, repair = binding_fixture
    head, base = (repair, OLD_BASE) if bootstrap or push else (historical, repair)
    head_ref = "bugfix/native-review-bootstrap-pin" if bootstrap else "feature/historical"
    tree = _git(repo, "rev-parse", f"{head}^{{tree}}")
    _git(repo, "update-ref", "HEAD", head)
    pull_request = _pull_request(head, base, head_ref, historical, repair, fault)
    event = {"after": head, "before": base} if push else {"pull_request": pull_request}
    event_file = tmp_path / "event.json"
    event_file.write_text(json.dumps(event))
    grant = _bootstrap_grant(repo, head, base, tree, repair, fault) if bootstrap and fault != "missing" else ""
    scenario = {"head": head, "history": historical, "repair": repair, "push": push, "fault": fault, "grant": grant}
    env = _selector_environment(event_file, runner, pull_request, scenario)
    workflow = yaml.safe_load((ROOT / WORKFLOW).read_text())
    steps = workflow["jobs"]["independent-review"]["steps"]
    selection = next(step for step in steps if step["name"] == "Select approved independent controller")
    result = subprocess.run(
        ["bash", "-c", selection["run"]], cwd=repo, env=env, capture_output=True, text=True, check=False, timeout=30
    )
    return result, runner / "native-independent-review", head, tree


def test_controller_binding_preserves_historical_subject(binding_fixture, tmp_path):
    result, output, head, tree = _selection(binding_fixture, tmp_path)
    assert result.returncode == 0, result.stderr
    receipt = json.loads((output / "output/controller-source.json").read_text())
    assert receipt["origin"] == "protected-event"
    assert receipt["source_revision"] == binding_fixture[3]
    assert receipt["merge_base"] == OLD_BASE
    assert (receipt["head"], receipt["tree"]) == (head, tree)
    assert receipt["controller_sha256"] == hashlib.sha256((ROOT / CONTROLLER).read_bytes()).hexdigest()


def test_controller_binding_accepts_exact_independent_bootstrap(binding_fixture, tmp_path):
    result, output, head, tree = _selection(binding_fixture, tmp_path, bootstrap=True)
    assert result.returncode == 0, result.stderr
    receipt = json.loads((output / "output/controller-source.json").read_text())
    assert receipt["origin"] == "independent-bootstrap"
    assert (receipt["head"], receipt["tree"]) == (head, tree)
    assert (output / "native_pr_review.py").read_bytes() == (ROOT / CONTROLLER).read_bytes()


@pytest.mark.parametrize(
    ("bootstrap", "fault"),
    [
        (False, "fork"),
        (False, "candidate"),
        (False, "old-controller"),
        (True, "missing"),
        (True, "bad-grant"),
        (True, "bad-bytes"),
        (True, "other-workflow"),
        (True, "other-branch"),
    ],
    ids=["fork", "candidate", "stale", "missing", "comparison", "bytes", "workflow", "branch"],
)
def test_controller_binding_rejects_unapproved_source(binding_fixture, tmp_path, bootstrap, fault):
    result, output, _, _ = _selection(binding_fixture, tmp_path, bootstrap=bootstrap, fault=fault)
    assert result.returncode != 0
    assert not (output / "native_pr_review.py").exists()


@pytest.mark.parametrize("fault", ["event", "subject"])
def test_controller_binding_rejects_event_or_capture_drift(binding_fixture, tmp_path, fault):
    result, output, _, _ = _selection(binding_fixture, tmp_path, fault=fault)
    assert result.returncode != 0
    assert "differs from" in result.stderr
    assert not (output / "native_pr_review.py").exists()


@pytest.mark.parametrize("protected", [True, False], ids=["protected", "unprotected"])
def test_controller_binding_on_push_requires_protected_event(binding_fixture, tmp_path, protected):
    result, output, head, tree = _selection(
        binding_fixture, tmp_path, push=True, fault="" if protected else "unprotected"
    )
    if protected:
        assert result.returncode == 0, result.stderr
        receipt = json.loads((output / "output/controller-source.json").read_text())
        assert (receipt["source_revision"], receipt["head"], receipt["tree"]) == (head, head, tree)
    else:
        assert result.returncode != 0
        assert not (output / "native_pr_review.py").exists()
