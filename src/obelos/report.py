"""Text of the examination of a set of records: the defects, the notes and the evaluations."""

from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path

from .check import Examination
from .peer_review.severity import SEVERITIES, severities
from .record_graph import RecordGraph
from .records import Defect, Record

Places = Mapping[str, Sequence[Path]]


def report(examination: Examination, places: Places) -> Iterator[str]:
    """Yield the lines of the report.

    Parameters
    ----------
    examination : Examination
        The defects, the notes and the records.
    places : mapping of str to sequence of Path
        The files that hold each record.
    """
    if examination.graph is not None:
        yield from _evaluations(examination.graph)
    if examination.notes:
        yield "Points to read again:"
        yield from (f"  {defect_line(note, places)}" for note in examination.notes)
        yield ""
    yield from (defect_line(defect, places) for defect in examination.defects)
    count = len(examination.defects)
    yield f"{count or "No"} {"defect" if count == 1 else "defects"} found."
    if examination.skipped:
        yield f"Not checked because of these defects: {", ".join(examination.skipped)}."


def defect_line(defect: Defect, places: Places) -> str:
    """Return the line of a defect or of a note."""
    files = ", ".join(dict.fromkeys(str(path) for path in places.get(defect.record, ())))
    place = f"{files}: {defect.record}" if files else defect.record
    return f"{place}: [{defect.rule}] {defect.text}"


def _evaluations(graph: RecordGraph) -> Iterator[str]:
    """Yield each appraisal with its outcome, and its findings for each round that uses it."""
    for appraisal in graph.of("appraisal"):
        if "part_of" in appraisal:
            continue
        yield appraisal["id"]
        conclusion = appraisal.get("outcome", {}).get("conclusion", "none recorded")
        yield f"  Outcome: {" ".join(conclusion.split())}"
        rounds = [r for r in graph.of("round") if r["appraisal"]["id"] == appraisal["id"]]
        for round_ in rounds:
            yield f"  {round_["id"]}"
            yield from (f"    {line}" for line in _round(graph, round_))
        if not rounds:
            yield from (f"  {line}" for line in _open_findings(graph, appraisal))
        yield ""


def _open_findings(graph: RecordGraph, appraisal: Record) -> Iterator[str]:
    """Yield the open findings of an appraisal with their criterion status."""
    rows = [
        (finding["criterion_status"], point.name)
        for point, finding in graph.open_points(appraisal).items()
        if point.kind == "finding"
    ]
    yield from _table("Status", rows)


def _round(graph: RecordGraph, round_: Record) -> Iterator[str]:
    """Yield the options selected in a round, and its open findings by severity."""
    venue = graph.get(graph.get(round_["assignment"])["venue"])
    labels = {field["id"]: field["label"] for field in venue["report_form"]}
    for answer in round_.get("answers", []):
        if "option" in answer:
            yield f"{labels.get(answer["field"], answer["field"])}: {answer["option"]}"
    rows = [(severity, unit.name) for unit, severity in severities(graph, round_).items()]
    yield from _table("Severity", sorted(rows, key=lambda row: SEVERITIES.index(row[0])))


def _table(title: str, rows: Sequence[tuple[str, str]]) -> Iterator[str]:
    """Yield two aligned columns, or one line for an empty table."""
    if not rows:
        yield "No open finding"
        return
    width = max(len(title), *(len(value) for value, _ in rows))
    yield from (f"{value:<{width}}  {name}" for value, name in [(title, "Open finding"), *rows])
