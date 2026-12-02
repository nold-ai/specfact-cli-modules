"""User-facing report for disconnected normalized requirements."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer
from beartype import beartype
from icontract import ensure, require
from ruamel.yaml.error import YAMLError
from specfact_cli.models.project import ProjectBundle

from specfact_project.project.commands import _resolve_bundle


_DEFAULT_REPO = Path(".")


@beartype
@require(lambda repo: isinstance(repo, Path), "Repository path must be Path")
@ensure(lambda result: result is None, "Must return None")
def orphans(
    bundle: Annotated[str, typer.Option("--bundle", help="Name of an existing project bundle.")],
    repo: Annotated[
        Path,
        typer.Option("--repo", help="Path to repository.", exists=True, file_okay=False, dir_okay=True),
    ] = _DEFAULT_REPO,
) -> None:
    """Report disconnected requirements in a local project bundle."""
    bundle_name, bundle_dir = _resolve_bundle(repo, bundle)
    try:
        from specfact_cli.traceability import analyze_requirement_traceability
    except ImportError as error:
        typer.echo("Upgrade SpecFact CLI Core to a version with requirement traceability (0.56.2 verified).", err=True)
        raise typer.Exit(1) from error

    try:
        project_bundle = ProjectBundle.load_from_directory(bundle_dir)
        result = analyze_requirement_traceability(project_bundle, profile="startup")
    except (OSError, ValueError, YAMLError) as error:
        typer.echo(f"Cannot load project bundle {bundle_name}: {error}", err=True)
        raise typer.Exit(1) from error

    typer.echo(f"Orphan report for bundle {bundle_name} (advisory, supplied normalized requirements)")
    if not result.index.artifacts:
        typer.echo("No normalized requirements to inspect.")
    elif not result.orphans:
        typer.echo("No disconnected requirements found.")
    else:
        for finding in result.orphans:
            typer.echo(finding.requirement_id)
