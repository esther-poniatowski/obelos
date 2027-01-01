"""
Command-line interface for the `obelos` package.

Defines commands available via `python -m obelos` or `obelos` if installed as a script.

Commands
--------
check : Validate the records of an evaluation, and display the severity of its findings.
report-documents : Write the resolved record of each document of the report of a round.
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
from .peer_review.report_document import (
    UnresolvedValue,
    dump,
    report_documents,
    shipped_patterns,
    stopping_defects,
    unnamed_passages,
)
from .record_files import read_records, with_shipped
from .report import defect_line, report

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


@app.command("report-documents")
def cli_report_documents(
    round_id: str = typer.Argument(..., metavar="ROUND", help="Identifier of the round."),
    paths: list[Path] = typer.Argument(
        ..., exists=True, metavar="PATHS...", help="Files and folders that hold the records."
    ),
    output: Path = typer.Option(
        ...,
        "--output",
        "-o",
        file_okay=False,
        help="Folder that receives one YAML file per document, named after the document.",
    ),
) -> None:
    """Write the resolved record of each document that an answer of a round uploads.

    Each record holds the findings that the sections select, with their severity and their printed
    reference, under the contract obelos:report-document@1. A template typesets the document from
    the record alone. The command writes the records despite a violated rule, lists the violations
    in each record and displays them. A point both shown and omitted, or a point hidden from the
    authors, stops the command before any file is written. Exit with status 1 when the command
    stops, and with status 2 when the round is not among the records read.
    """
    found = read_records(paths)
    found = with_shipped(found)
    examination = check(found.records, unread=found.defects)
    graph = examination.graph
    if graph is None:
        for line in report(examination, found.places):
            typer.echo(line)
        typer.echo(
            "No document written: the defects above stop the check before the rules of rounds."
        )
        raise typer.Exit(1)
    round_ = graph.records.get(round_id)
    if round_ is None or round_ not in graph.of("round"):
        raise typer.BadParameter(f"no round {round_id} among the records read", param_hint="ROUND")
    stops = stopping_defects(examination.defects, round_)
    if stops:
        for defect in stops:
            typer.echo(defect_line(defect, found.places))
        typer.echo("No document written: a document would show an omitted point or hide a point.")
        raise typer.Exit(1)
    try:
        documents = report_documents(graph, round_, examination.defects, shipped_patterns())
    except UnresolvedValue as error:
        typer.echo(f"No document written: {error}.")
        raise typer.Exit(1) from error
    for defect in examination.defects:
        typer.echo(f"Warning: {defect_line(defect, found.places)}")
    for document in documents:
        for passage in unnamed_passages(document):
            typer.echo(
                f"Warning: the passage {passage} of the document {document["document"]} has neither"
                " a source label nor a title, so it prints its identifier in words; give it a title."
            )
    output.mkdir(parents=True, exist_ok=True)
    for document in documents:
        path = output / f"{document["document"]}.yml"
        path.write_text(dump(document), encoding="utf-8")
        typer.echo(f"Wrote {path}")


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
