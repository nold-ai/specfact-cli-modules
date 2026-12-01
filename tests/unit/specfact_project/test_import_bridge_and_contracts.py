"""Exercise bridge imports and persisted API contracts against real files."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path

import pytest
import yaml
from specfact_cli.models.plan import Feature, PlanBundle, Product, Story
from specfact_cli.models.source_tracking import SourceTracking
from specfact_cli.utils.bundle_loader import load_project_bundle
from specfact_cli.utils.structure import SpecFactStructure
from typer.testing import CliRunner, Result

from specfact_codebase.code.commands import app
from specfact_project.import_cmd.commands import _extract_contracts


def _invoke_bridge(repo: Path, *args: str) -> Result:
    return CliRunner().invoke(app, ["import", "from-bridge", "--repo", str(repo), *args])


def _write_speckit_feature(repo: Path, key: str, title: str) -> None:
    directory = repo / "specs" / key
    directory.mkdir(parents=True)
    (directory / "spec.md").write_text(
        f"""# Feature Specification: {title}

## User Scenarios & Testing

### User Story 1 - Read a widget (Priority: P1)

As a reader, I want to look up a widget so that I can see its name.

## Requirements

- **FR-001**: System MUST show the widget name.
""",
        encoding="utf-8",
    )


def _assert_speckit_preview_without_artifacts(tmp_path: Path, report: Path) -> None:
    preview = _invoke_bridge(tmp_path, "--dry-run", "--report", str(report))
    assert preview.exit_code == 0, preview.output
    assert "Features Found: 1" in preview.output
    no_write = _invoke_bridge(tmp_path)
    assert no_write.exit_code == 0, no_write.output
    assert "Use --write" in no_write.output
    assert not (tmp_path / ".specfact").exists()
    assert not report.exists()


def _assert_speckit_workflow(repo: Path) -> Path:
    protocol = repo / ".specfact" / "protocols" / "workflow.protocol.yaml"
    assert "COMPLETE" in yaml.safe_load(protocol.read_text(encoding="utf-8"))["states"]
    workflow = repo / ".github" / "workflows" / "specfact-gate.yml"
    assert "specfact project health-check" in workflow.read_text(encoding="utf-8")
    return protocol


def test_speckit_import_writes_and_extends_the_bundle(tmp_path: Path) -> None:
    (tmp_path / ".specify").mkdir()
    _write_speckit_feature(tmp_path, "001-widget-catalog", "Widget catalog")
    report = tmp_path / "migration" / "report.md"
    _assert_speckit_preview_without_artifacts(tmp_path, report)

    first_import = _invoke_bridge(tmp_path, "--write", "--report", str(report))
    assert first_import.exit_code == 0, first_import.output
    assert "Import complete!" in first_import.output
    bundle_dir = SpecFactStructure.project_dir(base_path=tmp_path, bundle_name="main")
    bundle = load_project_bundle(bundle_dir)
    assert {feature.title for feature in bundle.features.values()} == {"Widget catalog"}
    feature = next(iter(bundle.features.values()))
    assert [story.title for story in feature.stories] == ["Read a widget"]
    assert "**Features Extracted**: 1" in report.read_text(encoding="utf-8")
    assert "**Total Stories**: 1" in report.read_text(encoding="utf-8")
    protocol = _assert_speckit_workflow(tmp_path)

    _write_speckit_feature(tmp_path, "002-widget-history", "Widget history")
    second_import = _invoke_bridge(tmp_path, "--write", "--report", str(report))
    assert second_import.exit_code == 0, second_import.output
    assert "Import complete!" in second_import.output
    updated = load_project_bundle(bundle_dir)
    assert {feature.title for feature in updated.features.values()} == {"Widget catalog", "Widget history"}
    assert "**Features Extracted**: 2" in report.read_text(encoding="utf-8")

    malformed_protocol = "states: [\n"
    protocol.write_text(malformed_protocol, encoding="utf-8")
    report.unlink()
    malformed_run = _invoke_bridge(tmp_path, "--write", "--report", str(report))
    assert malformed_run.exit_code == 0, malformed_run.output
    assert "Protocol loading failed" in malformed_run.output
    assert protocol.read_text(encoding="utf-8") == malformed_protocol
    assert not report.exists()


def test_openspec_import_preserves_the_source_specification(tmp_path: Path) -> None:
    spec = tmp_path / "openspec" / "specs" / "widget-search" / "spec.md"
    spec.parent.mkdir(parents=True)
    spec_content = """# Widget search

## Purpose

Find widgets by their name.

## Requirements

### Requirement: Search widgets

The service SHALL return widgets with a matching name.

#### Scenario: A match exists

- **WHEN** a reader searches for an existing widget
- **THEN** its name is returned
"""
    spec.write_text(spec_content, encoding="utf-8")

    result = _invoke_bridge(tmp_path, "--adapter", "auto", "--write")

    assert result.exit_code == 0, result.output
    assert "Importing openspec project" in result.output
    bundle_dir = SpecFactStructure.project_dir(base_path=tmp_path, bundle_name="main")
    feature = load_project_bundle(bundle_dir).features["widget-search"]
    assert feature.title == "Widget search"
    assert feature.source_tracking is not None
    assert feature.source_tracking.tool == "openspec"
    assert spec.read_text(encoding="utf-8") == spec_content


@pytest.mark.parametrize(
    ("adapter", "layout", "message"),
    [
        ("auto", None, "Could not auto-detect adapter"),
        ("unsupported", None, "Unsupported adapter: unsupported"),
        ("openspec", ".specify", "Not a openspec repository"),
        ("speckit", ".specify", "No features found in speckit repository"),
    ],
)
def test_bridge_import_explains_unusable_sources(
    tmp_path: Path, adapter: str, layout: str | None, message: str
) -> None:
    if layout:
        (tmp_path / layout).mkdir()
    report = tmp_path / "report.md"

    result = _invoke_bridge(tmp_path, "--adapter", adapter, "--write", "--report", str(report))

    assert result.exit_code == 1, result.output
    assert message in result.output
    assert not (tmp_path / ".specfact" / "projects" / "main" / "bundle.manifest.yaml").exists()
    assert not report.exists()


def test_bridge_import_redirects_github_backlogs_without_importing(tmp_path: Path) -> None:
    git_config = tmp_path / ".git" / "config"
    git_config.parent.mkdir()
    git_config.write_text('[remote "origin"]\n    url = https://github.com/example/widgets.git\n', encoding="utf-8")

    result = _invoke_bridge(tmp_path, "--adapter", "auto", "--write")

    assert result.exit_code == 1, result.output
    assert "backlog adapter" in result.output
    assert "specfact project sync bridge --adapter github" in result.output
    assert not (tmp_path / ".specfact").exists()


def test_speckit_import_reports_a_stale_feature_branch(tmp_path: Path) -> None:
    (tmp_path / ".specify").mkdir()
    _write_speckit_feature(tmp_path, "001-widget-catalog", "Widget catalog")
    spec = tmp_path / "specs" / "001-widget-catalog" / "spec.md"
    spec.write_text(
        "---\n**Feature Branch**: `002-old-widget-catalog`\n---\n\n" + spec.read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    result = _invoke_bridge(tmp_path, "--write")

    assert result.exit_code == 1, result.output
    assert "Artifact not found for 002-old-widget-catalog" in result.output
    assert "No specifications were imported successfully" in result.output
    bundle_dir = SpecFactStructure.project_dir(base_path=tmp_path, bundle_name="main")
    assert not load_project_bundle(bundle_dir).features


def test_speckit_import_keeps_the_bundle_when_workflow_cannot_be_written(tmp_path: Path) -> None:
    (tmp_path / ".specify").mkdir()
    _write_speckit_feature(tmp_path, "001-widget-catalog", "Widget catalog")
    blocked_workflow_dir = tmp_path / ".github" / "workflows"
    blocked_workflow_dir.parent.mkdir()
    blocked_workflow_dir.write_text("existing file\n", encoding="utf-8")

    result = _invoke_bridge(tmp_path, "--write")

    assert result.exit_code == 0, result.output
    assert "GitHub Action workflow generation failed" in result.output
    assert blocked_workflow_dir.read_text(encoding="utf-8") == "existing file\n"
    bundle_dir = SpecFactStructure.project_dir(base_path=tmp_path, bundle_name="main")
    assert {feature.title for feature in load_project_bundle(bundle_dir).features.values()} == {"Widget catalog"}


@pytest.mark.parametrize("pool", ["sequential", "thread", "process"])
def test_contract_import_writes_and_refreshes_openapi(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, pool: str
) -> None:
    monkeypatch.setenv("TEST_MODE", "true" if pool == "sequential" else "false")
    monkeypatch.setenv("SPECFACT_CONTRACT_POOL", pool)
    source = tmp_path / "api.py"
    source.write_text(
        'from fastapi import FastAPI\n\napp = FastAPI()\n\n@app.get("/widgets")\ndef get_widgets() -> list[str]:\n'
        '    return ["wheel"]\n',
        encoding="utf-8",
    )
    (tmp_path / "test_api.py").write_text(
        "from fastapi.testclient import TestClient\n\nfrom api import app\n\n"
        'def test_list_widgets():\n    client = TestClient(app)\n    response = client.get("/widgets")\n'
        '    assert response.status_code == 200\n    assert response.json() == ["wheel"]\n',
        encoding="utf-8",
    )
    (tmp_path / "names.py").write_text('DEFAULT_NAME = "wheel"\n', encoding="utf-8")
    feature = Feature(
        key="FEATURE-WIDGETS",
        title="Widget catalog API",
        stories=[
            Story.model_validate(
                {"key": "STORY-LIST", "title": "List widgets", "test_functions": ["test_api.py::test_list_widgets"]}
            ),
            Story.model_validate({"key": "STORY-NAME", "title": "Name a widget"}),
        ],
        source_tracking=SourceTracking(
            implementation_files=["api.py", "removed.py"], test_functions=["test_api.py::test_list_widgets"]
        ),
    )
    bundle = PlanBundle.model_validate(
        {
            "product": Product(themes=["Widget catalog"]),
            "features": [
                feature,
                Feature(
                    key="FEATURE-NAMES",
                    title="Widget names",
                    source_tracking=SourceTracking(implementation_files=["names.py"]),
                ),
                Feature(key="FEATURE-UNTRACKED", title="Untracked widget"),
            ],
        }
    )
    feature = bundle.features[0]
    bundle_dir = tmp_path / "bundle"
    events: list[object] = []

    generated = _extract_contracts(tmp_path, bundle_dir, bundle, True, events.append)

    assert generated.keys() == {feature.key}
    assert feature.contract == "contracts/FEATURE-WIDGETS.openapi.yaml"
    contract_path = bundle_dir / feature.contract
    assert yaml.safe_load(contract_path.read_text(encoding="utf-8")) == generated[feature.key]
    operation = generated[feature.key]["paths"]["/widgets"]["get"]
    response_content = operation["responses"]["200"]["content"]["application/json"]
    assert response_content["examples"]["test-example"]["value"] == ["wheel"]
    assert bundle.features[1].contract is None
    assert _extract_contracts(tmp_path, bundle_dir, bundle, False, events.append) == generated

    assert feature.source_tracking is not None
    feature.source_tracking.file_hashes[str(source)] = sha256(source.read_bytes()).hexdigest()
    assert feature.key not in _extract_contracts(tmp_path, bundle_dir, bundle, True, events.append)
    assert yaml.safe_load(contract_path.read_text(encoding="utf-8")) == generated[feature.key]

    contract_path.unlink()
    regenerated = _extract_contracts(tmp_path, bundle_dir, bundle, True, events.append)
    assert regenerated == generated
    assert yaml.safe_load(contract_path.read_text(encoding="utf-8")) == generated[feature.key]

    source.write_text(source.read_text(encoding="utf-8").replace('"/widgets"', '"/catalog"'), encoding="utf-8")
    updated = _extract_contracts(tmp_path, bundle_dir, bundle, True, events.append)
    assert set(updated[feature.key]["paths"]) == {"/catalog"}
    assert yaml.safe_load(contract_path.read_text(encoding="utf-8")) == updated[feature.key]


@pytest.mark.parametrize("regenerate", [False, True], ids=["read-cache", "regenerate"])
def test_contract_import_ignores_removed_source_and_contract(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], regenerate: bool
) -> None:
    bundle = PlanBundle.model_validate(
        {
            "product": Product(themes=["Widget catalog"]),
            "features": [
                Feature(
                    key="FEATURE-WIDGETS",
                    title="Removed widgets API",
                    contract="contracts/FEATURE-WIDGETS.openapi.yaml",
                    source_tracking=SourceTracking(implementation_files=["removed.py"]),
                )
            ],
        }
    )
    bundle_dir = tmp_path / "bundle"
    events: list[object] = []

    assert not _extract_contracts(tmp_path, bundle_dir, bundle, regenerate, events.append)

    output = capsys.readouterr().out
    if regenerate:
        assert "No features with implementation files" in output
    else:
        assert "Skipping contract extraction" in output
    assert not list((bundle_dir / "contracts").glob("*.yaml"))
