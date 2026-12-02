"""project module in specfact_project bundle."""

from specfact_project.project.commands import app
from specfact_project.project.orphan_report import orphans


app.command("orphans")(orphans)


__all__ = ["app"]
