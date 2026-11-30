from __future__ import annotations

import hashlib
import io
import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest
import yaml
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


REPO_ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = REPO_ROOT / ".github/workflows/publish-modules.yml"


def _workflow() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _publish_job() -> dict:
    return _workflow()["jobs"]["publish"]


def _publish_step() -> dict:
    return next(step for step in _publish_job()["steps"] if step["name"] == "Publish changed bundles into registry")


def _run_publish_step(tmp_path: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    script = _publish_step()["run"].removeprefix("python - <<'PY'\n").removesuffix("\nPY\n")
    return subprocess.run(
        [sys.executable, "-c", script],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_publication_requires_consent_on_protected_main() -> None:
    workflow = _workflow()
    triggers = workflow[True]
    assert set(triggers) == {"workflow_dispatch"}
    assert triggers["workflow_dispatch"]["inputs"]["publish"]["type"] == "boolean"
    assert triggers["workflow_dispatch"]["inputs"]["publish"]["default"] is False
    assert "inputs.publish == true" in _publish_job()["if"]
    assert "refs/heads/dev" not in _publish_job()["if"]
    assert "[skip ci]" not in WORKFLOW.read_text(encoding="utf-8")


def test_publish_uses_only_protected_replacement_secrets() -> None:
    job = _publish_job()
    assert job["environment"] == "module-signing"
    for required in ("MODULE_PUBLICATION_ENABLED", "github.ref_protected", "refs/heads/main"):
        assert required in job["if"]
    step_env = _publish_step()["env"]
    assert step_env["SPECFACT_MODULE_PRIVATE_SIGN_KEY"] == "${{ secrets.MODULE_SIGNING_PRIVATE_KEY_V2 }}"
    assert step_env["SPECFACT_MODULE_PRIVATE_SIGN_KEY_PASSPHRASE"] == (
        "${{ secrets.MODULE_SIGNING_PRIVATE_KEY_PASSPHRASE_V2 }}"
    )


def _prepare_publish_workspace(tmp_path: Path, version: str, case: str) -> None:
    bundle = "specfact-example"
    module_id = f"nold-ai/{bundle}"
    source = tmp_path / "packages" / bundle
    source.mkdir(parents=True)
    manifest = source / "module-package.yaml"
    manifest.write_text(
        yaml.safe_dump({"name": module_id, "version": version, "core_compatibility": ">=0.55.4"}),
        encoding="utf-8",
    )
    (source / "commands.py").write_text("enabled = True\n", encoding="utf-8")
    registry = tmp_path / "registry"
    artifacts = registry / "modules"
    signatures = registry / "signatures"
    artifacts.mkdir(parents=True)
    signatures.mkdir()
    candidates = registry / "candidates/v2-cutover"
    candidates.mkdir(parents=True)
    (candidates / "inventory.json").write_text("[]\n", encoding="utf-8")
    registry_index = registry / "index.json"
    registry_index.write_text(json.dumps({"modules": [{"id": module_id, "latest_version": "1.0.0"}]}))
    previous = artifacts / f"{bundle}-1.0.0.tar.gz"
    previous.write_bytes(b"previous release")
    previous_signature = signatures / f"{bundle}-1.0.0.tar.sig"
    previous_signature.write_bytes(b"previous signature\n")
    if case == "occupied-artifact":
        (artifacts / f"{bundle}-{version}.tar.gz").write_bytes(b"reserved artifact")

    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for name in ("sign-modules.py", "verify-modules-signature.py", "publish-module.py", "publish_module.py"):
        shutil.copyfile(REPO_ROOT / "scripts" / name, scripts / name)
    shutil.copyfile(REPO_ROOT / "publish_bundle_selection.py", tmp_path / "publish_bundle_selection.py")

    ci = tmp_path / "ci"
    ci.mkdir()
    (ci / "official-module-release-cutoff.json").write_text(
        json.dumps({"latest": {module_id: "1.0.0"}, "archives": {}}),
    )


def _publish_environment(tmp_path: Path, case: str) -> dict[str, str]:
    ci = tmp_path / "ci"
    bundle = "specfact-example"
    key = Ed25519PrivateKey.generate()
    public = key.public_key()
    (ci / "module-signing-public-next.pem").write_bytes(
        public.public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo),
    )
    fingerprint = hashlib.sha256(
        public.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    ).hexdigest()
    if case == "wrong-key":
        key = Ed25519PrivateKey.generate()
    pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.BestAvailableEncryption(b"temporary test key"),
    )

    return {
        "PATH": str(Path(sys.executable).parent),
        "BUNDLES_JSON": json.dumps([bundle]),
        "GITHUB_REF_NAME": "main",
        "EXPECTED_PUBLIC_KEY_SHA256": fingerprint,
        "SPECFACT_MODULE_PRIVATE_SIGN_KEY": "" if case == "missing-key" else pem.decode(),
        "SPECFACT_MODULE_PRIVATE_SIGN_KEY_PASSPHRASE": "temporary test key",
    }


def _assert_registry_publication(tmp_path: Path, version: str, case: str) -> None:
    bundle = "specfact-example"
    registry = tmp_path / "registry"
    manifest = tmp_path / "packages" / bundle / "module-package.yaml"
    entry = json.loads((registry / "index.json").read_text())["modules"][0]
    if case == "new-version":
        archive = registry / "modules" / f"{bundle}-{version}.tar.gz"
        assert entry["latest_version"] == version
        assert entry["checksum_sha256"] == hashlib.sha256(archive.read_bytes()).hexdigest()
        assert entry["core_compatibility"] == ">=0.55.4"
        assert (registry / "signatures" / f"{bundle}-{version}.tar.sig").is_file()
    else:
        assert entry["latest_version"] == "1.0.0"
        assert "integrity" not in yaml.safe_load(manifest.read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        ("already-published", None),
        ("new-version", None),
        ("missing-key", "encrypted replacement signing key"),
        ("wrong-key", "does not match the pinned replacement key"),
        ("occupied-artifact", "Cannot replace existing"),
    ],
)
def test_publish_step_signs_new_release_and_preserves_old_artifacts(
    tmp_path: Path, case: str, expected: str | None
) -> None:
    version = "1.0.0" if case == "already-published" else "1.0.1"
    _prepare_publish_workspace(tmp_path, version, case)
    registry = tmp_path / "registry"
    previous = registry / "modules/specfact-example-1.0.0.tar.gz"
    previous_signature = registry / "signatures/specfact-example-1.0.0.tar.sig"
    result = _run_publish_step(tmp_path, _publish_environment(tmp_path, case))
    assert previous.read_bytes() == b"previous release"
    assert previous_signature.read_bytes() == b"previous signature\n"
    if expected:
        assert result.returncode != 0
        assert expected in result.stderr
    else:
        assert result.returncode == 0, result.stderr
    _assert_registry_publication(tmp_path, version, case)


def test_publish_skips_current_release_and_continues_with_next_bundle(tmp_path: Path) -> None:
    _prepare_publish_workspace(tmp_path, "1.0.0", "already-published")
    artifacts = tmp_path / "registry/modules"
    previous = artifacts / "specfact-example-1.0.0.tar.gz"
    previous_checksum = previous.with_suffix(".gz.sha256")
    previous_checksum.write_text(hashlib.sha256(previous.read_bytes()).hexdigest(), encoding="utf-8")
    previous_signature = tmp_path / "registry/signatures/specfact-example-1.0.0.tar.sig"
    frozen = {path: path.read_bytes() for path in (previous, previous_checksum, previous_signature)}

    new_bundle = tmp_path / "packages/specfact-next"
    new_bundle.mkdir()
    (new_bundle / "module-package.yaml").write_text("name: nold-ai/specfact-next\nversion: 1.0.1\n", encoding="utf-8")
    env = _publish_environment(tmp_path, "mixed")
    env["BUNDLES_JSON"] = json.dumps(["specfact-example", "specfact-next"])
    result = _run_publish_step(tmp_path, env)
    assert result.returncode == 0, result.stderr
    assert "Skipping specfact-example" in result.stdout
    assert (artifacts / "specfact-next-1.0.1.tar.gz").is_file()
    assert {path: path.read_bytes() for path in frozen} == frozen


def _stage_reviewed_archive(root: Path, manifest: Path, version: str, case: str) -> tuple[Path, str]:
    signature = yaml.safe_load(manifest.read_bytes())["integrity"]["signature"] + "\n"
    if case == "signature":
        signature = "wrong signature\n"

    candidates = root / "registry/candidates/v2-cutover"
    bundle = manifest.parent.name
    archive_name = f"{bundle}-{version}.tar.gz"
    candidate = candidates / archive_name
    with tarfile.open(candidate, mode="w:gz") as archive:
        archive.add(manifest, arcname=f"{bundle}/module-package.yaml")
        archive.add(manifest.parent / "commands.py", arcname=f"{bundle}/commands.py")
        if case == "archive-member":
            extra = tarfile.TarInfo(f"{bundle}/tests/unreviewed.py")
            archive.addfile(extra, io.BytesIO())
    digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
    (candidates / f"{archive_name}.sha256").write_text(digest + "\n", encoding="utf-8")
    signature_file = f"{bundle}-{version}.tar.sig"
    (candidates / signature_file).write_text(signature, encoding="utf-8")
    (candidates / "inventory.json").write_text(
        json.dumps([{"module": f"nold-ai/{bundle}", "new_version": version, "new_archive": digest}]),
        encoding="utf-8",
    )
    if case == "archive-missing":
        candidate.unlink()
    if case == "archive-digest":
        candidate.write_bytes(candidate.read_bytes() + b"changed archival bytes")
    return candidate, digest


def _stage_published_version_conflict(registry: Path, candidate: Path, version: str) -> None:
    destination = registry / "modules" / candidate.name
    destination.write_bytes(b"other bytes already published at this version")
    entry = {
        "id": "nold-ai/specfact-example",
        "latest_version": version,
        "checksum_sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
    }
    (registry / "index.json").write_text(json.dumps({"modules": [entry]}), encoding="utf-8")


def _assert_reviewed_candidate_result(
    registry: Path, candidate: Path, digest: str, case: str, result: subprocess.CompletedProcess[str]
) -> None:
    signature_sidecar = candidate.with_name(candidate.name.removesuffix(".gz") + ".sig")
    destination = registry / "modules" / candidate.name
    destination_signature = registry / "signatures" / signature_sidecar.name
    entry = json.loads((registry / "index.json").read_text(encoding="utf-8"))["modules"][0]
    if case == "valid":
        assert result.returncode == 0, result.stderr
        assert destination.read_bytes() == candidate.read_bytes()
        assert destination_signature.read_bytes() == signature_sidecar.read_bytes()
        assert destination.with_suffix(".gz.sha256").read_text(encoding="utf-8") == digest + "\n"
        assert entry["checksum_sha256"] == digest
        return
    assert result.returncode != 0
    if case == "version-conflict":
        assert destination.read_bytes() == b"other bytes already published at this version"
        assert entry["latest_version"] == "1.0.1"
    else:
        assert not destination.exists()
        assert not destination_signature.exists()
        assert entry["latest_version"] == "1.0.0"


@pytest.mark.parametrize(
    "case", ["valid", "archive-missing", "archive-digest", "archive-member", "signature", "version-conflict"]
)
def test_publish_step_promotes_only_the_reviewed_candidate(tmp_path: Path, case: str) -> None:
    version = "1.0.1"
    bundle = "specfact-example"
    _prepare_publish_workspace(tmp_path, version, case)
    env = _publish_environment(tmp_path, case)
    source = tmp_path / "packages" / bundle
    manifest = source / "module-package.yaml"
    subprocess.run(
        [sys.executable, "scripts/sign-modules.py", "--payload-from-filesystem", str(manifest)],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    manifest_bytes = manifest.read_bytes()
    candidate, digest = _stage_reviewed_archive(tmp_path, manifest, version, case)
    registry = tmp_path / "registry"
    if case == "version-conflict":
        _stage_published_version_conflict(registry, candidate, version)
    result = _run_publish_step(tmp_path, env)
    assert manifest.read_bytes() == manifest_bytes
    _assert_reviewed_candidate_result(registry, candidate, digest, case, result)
