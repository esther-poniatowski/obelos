"""Content of the report of a round: the documents uploaded and the points of each section.

The rules of a round and the resolved documents both read this selection. Each function returns the
points in the order of the document, so a reader that needs only membership converts the result to a
set.
"""

from collections.abc import Iterable, Iterator

from ..record_graph import Point, RecordGraph, Unit, unit_of
from ..records import Record
from .severity import SEVERITIES, severities


def sections(round_: Record) -> list[Record]:
    """Return the sections of every document of a round."""
    return [section for document in round_.get("documents", []) for section in document["sections"]]


def venue(graph: RecordGraph, round_: Record) -> Record:
    """Return the venue of a round."""
    return graph.get(graph.get(round_["assignment"])["venue"])


def uploaded(round_: Record) -> Iterator[tuple[Record, Record]]:
    """Yield each answer that uploads a document, with the document."""
    documents = {document["id"]: document for document in round_.get("documents", [])}
    for answer in round_.get("answers", []):
        for file in answer.get("files", []):
            if file.get("document") in documents:
                yield answer, documents[file["document"]]


def readers(graph: RecordGraph, round_: Record, answer: Record) -> list[str]:
    """Return the readers of the field of the report form that an answer fills."""
    form = {field["id"]: field for field in venue(graph, round_)["report_form"]}
    return [entry["reader"] for entry in form.get(answer["field"], {}).get("readers", [])]


def selected(graph: RecordGraph, round_: Record, section: Record) -> list[Unit]:
    """Return the findings that a section of a document presents, in their order.

    A section grouped by themes presents the findings of its themes first, in the order of the
    themes, then the findings that its selection holds outside every theme.
    """
    if section["content"] == "overview":
        appraisal = graph.get(round_["appraisal"])
        return _unique(
            unit
            for entry in appraisal.get("overview", [])
            for unit in [
                *(Unit(appraisal["id"], name) for name in entry.get("findings", [])),
                *(unit_of(address) for address in entry.get("linked_findings", [])),
            ]
        )
    if section["content"] == "strengths":
        appraisal = graph.get(round_["appraisal"])
        return [
            Unit(file["id"], finding["id"])
            for file in graph.files(appraisal)
            for finding in file.get("findings", [])
            if finding["criterion_status"] == "met"
        ]
    if section["content"] != "findings":
        return []
    named = [unit_of(a) for a in section.get("findings", [])]
    named += [unit_of(a) for theme in section.get("themes", []) for a in theme["findings"]]
    if "findings" in section:
        return _unique(named)
    return _unique([*named, *by_severity(graph, round_, section)])


def by_severity(graph: RecordGraph, round_: Record, section: Record) -> list[Unit]:
    """Return the open findings that a section selects by severity, without the omitted ones.

    The findings follow the order of the appraisal, the points of earlier versions first.
    """
    omitted = {point.unit for entry in round_.get("omitted", []) if (point := graph.point(entry))}
    wanted = set(section.get("severities", SEVERITIES))
    classes = severities(graph, round_)
    return [
        unit for unit, severity in classes.items() if severity in wanted and unit not in omitted
    ]


def shown_changes(graph: RecordGraph, round_: Record, document: Record) -> list[str]:
    """Return the changes that a document presents, in the order of the round."""
    findings = {unit for s in document["sections"] for unit in selected(graph, round_, s)}
    contents = {section["content"] for section in document["sections"]}
    shown = []
    for change in round_.get("changes", []):
        if {unit_of(a) for a in change.get("findings", [])} & findings:
            shown.append(change["id"])
        elif "literature" in contents and "references" in change:
            shown.append(change["id"])
        elif "additions" in contents and "benefit" in change and "references" not in change:
            shown.append(change["id"])
    return shown


def questions_to_the_authors(graph: RecordGraph, appraisal: Record) -> list[Point]:
    """Return the open questions whose answer is expected from the authors, in their order."""
    return [
        Point("question", file["id"], question["id"])
        for file in graph.files(appraisal)
        for question in file.get("questions", [])
        if question["status"] == "open" and question["addressee"] == "authors"
    ]


def _unique(units: Iterable[Unit]) -> list[Unit]:
    """Return the units once each, in the order of their first occurrence."""
    return list(dict.fromkeys(units))
