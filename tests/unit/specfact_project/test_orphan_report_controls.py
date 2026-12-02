"""Empty-input and failure controls for the public Project orphan report."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from specfact_cli.models.plan import Product
from specfact_cli.models.project import BundleManifest, BundleVersions, ProjectBundle
from typer.testing import CliRunner

from specfact_project.project.commands import app


def _save_empty_bundle(repo: Path, bundle_name: str) -> Path:
    bundle_dir = repo / ".specfact/projects" / bundle_name
    ProjectBundle(
        manifest=BundleManifest(
            versions=BundleVersions(schema="1.0", project="0.1.0"),
            schema_metadata=None,
            project_metadata=None,
        ),
        bundle_name=bundle_name,
        product=Product(themes=[], releases=[]),
    ).save_to_directory(bundle_dir)
    return bundle_dir


def test_project_orphans_explains_empty_requirements(tmp_path: Path) -> None:
    bundle_name = "empty-requirements"
    _save_empty_bundle(tmp_path, bundle_name)

    result = CliRunner().invoke(app, ["orphans", "--repo", str(tmp_path), "--bundle", bundle_name])

    assert result.exit_code == 0, result.output
    assert bundle_name in result.stdout
    assert "No normalized requirements" in result.stdout


def test_project_orphans_reports_invalid_bundle(tmp_path: Path) -> None:
    bundle_name = "invalid-bundle"
    bundle_dir = _save_empty_bundle(tmp_path, bundle_name)
    manifest = bundle_dir / "bundle.manifest.yaml"
    malformed = b"versions: [\n"
    manifest.write_bytes(malformed)

    result = CliRunner().invoke(app, ["orphans", "--repo", str(tmp_path), "--bundle", bundle_name])

    assert result.exit_code == 1, result.output
    assert "Cannot load project bundle" in result.stderr
    assert bundle_name in result.stderr
    assert "bundle.manifest.yaml" in result.stderr
    assert manifest.read_bytes() == malformed


def test_project_orphans_on_older_core_preserves_other_project_commands(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bundle_name = "older-core"
    _save_empty_bundle(tmp_path, bundle_name)
    monkeypatch.setitem(sys.modules, "specfact_cli.traceability", None)
    runner = CliRunner()

    result = runner.invoke(app, ["orphans", "--repo", str(tmp_path), "--bundle", bundle_name])
    other_command = runner.invoke(app, ["health-check", "--help"])

    assert other_command.exit_code == 0, other_command.output
    assert result.exit_code == 1, result.output
    assert "traceability" in result.stderr
    assert "Upgrade SpecFact CLI Core" in result.stderr
