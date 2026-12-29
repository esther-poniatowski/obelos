"""
Command-line interface for the `obelos` package.

Defines commands available via `python -m obelos` or `obelos` if installed as a script.

Commands
--------
check : Validate the records of an evaluation, and display the severity of its findings.
info : Display diagnostic information.

See Also
--------
typer.Typer
    Library for building CLI applications: https://typer.tiangolo.com/
"""

from pathlib import Path

import typer

from . import __version__, info
from .check import check
from .record_files import read_records, with_shipped
from .report import report

app = typer.Typer(add_completion=False, no_args_is_help=True)


@app.command("check")
def cli_check(
    paths: list[Path] = typer.Argument(
        ..., exists=True, metavar="PATHS...", help="Files and folders that hold the records."
    )
) -> None:
    """Validate the records of an evaluation, and display the severity of its findings.

    The criteria sets that Obelos ships are read beside the records given, so a mandate can cite them.
    Exit with status 1 when a rule is violated, and with status 2 when no path holds a record.
    """
    found = read_records(paths)
    if not found.records and not found.defects:
        raise typer.BadParameter("no YAML file holds a record of Obelos", param_hint="PATHS")
    found = with_shipped(found)
    examination = check(found.records, unread=found.defects)
    for line in report(examination, found.places):
        typer.echo(line)
    if examination.defects:
        raise typer.Exit(1)


@app.command("info")
def cli_info() -> None:
    """Display version and platform diagnostics."""
    typer.echo(info())


def _print_version(value: bool) -> None:
    """Print the version string and exit before any command is required.

    Parameters
    ----------
    value : bool
        Whether the option `-v`, `--version` is present.
    """
    if value:
        typer.echo(__version__)
        raise typer.Exit()


@app.callback()
def main_callback(
    _version: bool = typer.Option(
        False,
        "--version",
        "-v",
        callback=_print_version,
        is_eager=True,
        help="Show the package version and exit.",
    )
) -> None:
    """Root command for the package command-line interface."""
