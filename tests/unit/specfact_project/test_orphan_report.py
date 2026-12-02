"""Public Project command contract for disconnected normalized requirements."""

from __future__ import annotations

from pathlib import Path

from specfact_cli.models.plan import Product
from specfact_cli.models.project import BundleManifest, BundleVersions, ProjectBundle
from specfact_cli.models.requirements import (
    RequirementEvidenceLink,
    RequirementEvidenceLinkType,
    RequirementInput,
    RequirementSourceReference,
    RequirementSourceType,
)
from specfact_cli.requirements.context import attach_requirements_to_bundle
from typer.testing import CliRunner

from specfact_project.project.commands import app


def _snapshot(directory: Path) -> dict[Path, bytes]:
    return {path.relative_to(directory): path.read_bytes() for path in directory.rglob("*") if path.is_file()}


def test_project_orphans_reports_only_disconnected_requirements(tmp_path: Path) -> None:
    bundle_name = "orphan-fixture"
    bundle = ProjectBundle(
        manifest=BundleManifest(
            versions=BundleVersions(schema="1.0", project="0.1.0"),
            schema_metadata=None,
            project_metadata=None,
        ),
        bundle_name=bundle_name,
        product=Product(themes=[], releases=[]),
    )
    links = {
        "REQ-Z-ISOLATED": [],
        "REQ-PARENT": [
            RequirementEvidenceLink(link_type=RequirementEvidenceLinkType.REQUIREMENT, target="REQ-INCOMING")
        ],
        "REQ-INCOMING": [],
        "REQ-EXTERNAL": [
            RequirementEvidenceLink(link_type=RequirementEvidenceLinkType.TEST, target="tests/not-collected.py")
        ],
        "REQ-A-ISOLATED": [],
    }
    source = RequirementSourceReference(source_type=RequirementSourceType.DOCUMENT, locator="fixture-spec.md")
    requirements = [
        RequirementInput(
            schema_version="1",
            requirement_id=requirement_id,
            title=requirement_id,
            sources=[source],
            evidence_links=evidence_links,
        )
        for requirement_id, evidence_links in links.items()
    ]
    attach_requirements_to_bundle(bundle, requirements).save_to_directory(tmp_path / ".specfact/projects" / bundle_name)
    before = _snapshot(tmp_path)

    result = CliRunner().invoke(app, ["orphans", "--repo", str(tmp_path), "--bundle", bundle_name])

    assert result.exit_code == 0, result.output
    assert bundle_name in result.stdout
    assert result.stdout.count("REQ-A-ISOLATED") == 1
    assert result.stdout.count("REQ-Z-ISOLATED") == 1
    assert result.stdout.index("REQ-A-ISOLATED") < result.stdout.index("REQ-Z-ISOLATED")
    assert "REQ-INCOMING" not in result.stdout
    assert "REQ-PARENT" not in result.stdout
    assert "REQ-EXTERNAL" not in result.stdout
    assert "tests/not-collected.py" not in result.stdout
    assert not (tmp_path / ".specfact/trace").exists()
    assert _snapshot(tmp_path) == before
