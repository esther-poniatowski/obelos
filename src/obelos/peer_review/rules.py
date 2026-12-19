"""Rules of a round of peer review that its schema cannot state."""

from collections.abc import Iterator

from ..record_graph import Point, RecordGraph, unit_of
from ..records import Defect, Record
from ..shared_rules import type_defects, undeclared_passages
from .severity import severities

RULES = {
    "main-file": "A round names the main file of an appraisal.",
    "rounds": "The appraisals of two rounds of one assignment are linked.",
    "terms": "A round respects the instructions of the venue.",
    "form": "The answers match the report form.",
    "comment": "A comment cites changes and requests of its round.",
    "report": "Each open point is shown or omitted with a reason.",
    "hidden": "The authors can read each criticism and each question.",
    "severity": "A defect has a change or an argument against any change.",
    "contradiction": "Two entries of a round do not exclude each other.",
}

Defects = Iterator[Defect]


def address_defects(graph: RecordGraph) -> Defects:
    """Yield the changes, the arguments and the comments that cite a unit of another type."""
    for round_ in graph.of("round"):
        comments = [c for answer in round_.get("answers", []) for c in answer.get("comments", [])]
        findings = [entry["finding"] for entry in round_.get("without_remedy", [])]
        for item in [*round_.get("changes", []), *comments]:
            findings += item.get("findings", [])
        questions = [address for comment in comments for address in comment.get("questions", [])]
        yield from type_defects(graph, round_, findings, "finding")
        yield from type_defects(graph, round_, questions, "question")


def history_defects(graph: RecordGraph) -> Defects:
    """Yield the rounds that name a part file as their appraisal."""
    for round_ in graph.of("round"):
        if "part_of" in graph.get(round_["appraisal"]):
            text = f"appraisal names the part file {round_["appraisal"]["id"]}"
            yield Defect("main-file", round_["id"], text)


def relation_defects(graph: RecordGraph) -> Defects:
    """Yield the defects of the rounds."""
    for round_ in graph.of("round"):
        source = graph.get(graph.get(round_["appraisal"])["source"])
        yield from undeclared_passages(round_, source)
        yield from _succession(graph, round_)
        yield from _form(graph, round_)
        yield from _report(graph, round_)


def _venue(graph: RecordGraph, round_: Record) -> Record:
    """Return the venue of a round."""
    return graph.get(graph.get(round_["assignment"])["venue"])


def _succession(graph: RecordGraph, round_: Record) -> Defects:
    """Yield the rounds whose appraisals have no link, or a link that the venue excludes."""
    appraisal = graph.get(round_["appraisal"])
    if _venue(graph, round_).get("earlier_reviews") == "ignore":
        if "previous" in appraisal or any("follow_up" in f for f in graph.files(appraisal)):
            yield Defect("terms", round_["id"], "the venue excludes earlier reviews")
        return
    for other in graph.of("round"):
        same_assignment = other["assignment"]["id"] == round_["assignment"]["id"]
        if other["id"] == round_["id"] or not same_assignment:
            continue
        compared = graph.get(other["appraisal"])
        linked = compared["id"] in graph.ancestors(appraisal)
        if not linked and appraisal["id"] not in graph.ancestors(compared):
            yield Defect("rounds", round_["id"], f"no link leads to the appraisal of {other["id"]}")


def _form(graph: RecordGraph, round_: Record) -> Defects:
    """Yield the disagreements between the answers and the report form."""
    form = {field["id"]: field for field in _venue(graph, round_)["report_form"]}
    answers = {answer["field"]: answer for answer in round_.get("answers", [])}
    results = graph.get(round_["appraisal"]).get("results", [])
    graded = {result["criterion"] for result in results if "grade" in result}
    for name, answer in answers.items():
        field = form.get(name)
        if field is None:
            yield Defect("form", round_["id"], f"the form has no field {name}")
        elif "criterion" in field:
            yield Defect("form", round_["id"], f"{name} receives the grade of {field["criterion"]}")
        elif "options" in field and answer.get("option") not in field["options"]:
            yield Defect("form", round_["id"], f"{name} requires one of its options")
        elif "options" not in field and "option" in answer:
            yield Defect("form", round_["id"], f"{name} has no options")
    for name, field in form.items():
        complete = field["criterion"] in graded if "criterion" in field else name in answers
        if field.get("mandatory") and not complete:
            yield Defect("form", round_["id"], f"the mandatory field {name} has no answer")


def _shown(graph: RecordGraph, round_: Record) -> tuple[set[Point], set[Point]]:
    """Return the points shown to the authors, and the points shown to another reader."""
    form = {field["id"]: field for field in _venue(graph, round_)["report_form"]}
    changes = {change["id"]: change for change in round_.get("changes", [])}
    to_authors: set[Point] = set()
    to_others: set[Point] = set()
    for answer in round_.get("answers", []):
        readers = {reader["reader"] for reader in form.get(answer["field"], {}).get("readers", [])}
        shown = to_authors if "authors" in readers else to_others
        for comment in answer.get("comments", []):
            findings = list(comment.get("findings", []))
            for name in comment.get("changes", []):
                findings += changes.get(name, {}).get("findings", [])
            shown |= {Point("finding", *unit_of(address)) for address in findings}
            shown |= {Point("question", *unit_of(a)) for a in comment.get("questions", [])}
    return to_authors, to_others


def _questions_to_the_authors(graph: RecordGraph, appraisal: Record) -> set[Point]:
    """Return the open questions whose answer is expected from the authors."""
    return {
        Point("question", file["id"], question["id"])
        for file in graph.files(appraisal)
        for question in file.get("questions", [])
        if question["status"] == "open" and question["addressee"] == "authors"
    }


def _report(graph: RecordGraph, round_: Record) -> Defects:
    """Yield the points absent from the report, hidden from the authors or wrongly omitted."""
    where = round_["id"]
    appraisal = graph.get(round_["appraisal"])
    points = graph.open_points(appraisal)
    expected = set(points) | _questions_to_the_authors(graph, appraisal)
    to_authors, to_others = _shown(graph, round_)
    omitted = {point for entry in round_.get("omitted", []) if (point := graph.point(entry))}
    for point in expected - to_authors - to_others - omitted:
        yield Defect("report", where, f"the {point.kind} {point.name} is neither shown nor omitted")
    for point in expected & to_others - to_authors:
        yield Defect("hidden", where, f"the authors cannot read the {point.kind} {point.name}")
    for point in omitted - expected:
        yield Defect("report", where, f"the omitted {point.kind} {point.name} is not open")
    for point in omitted & (to_authors | to_others):
        yield Defect("contradiction", where, f"{point.name} is both shown and omitted")
    yield from _comments(round_)
    yield from _changes(graph, round_, points, omitted)


def _comments(round_: Record) -> Defects:
    """Yield the unknown entries that comments cite, and the entries that no comment cites."""
    comments = [c for answer in round_.get("answers", []) for c in answer.get("comments", [])]
    for section in ("changes", "requests"):
        declared = {item["id"] for item in round_.get(section, [])}
        cited = {name for comment in comments for name in comment.get(section, [])}
        for name in cited - declared:
            yield Defect("comment", round_["id"], f"the round has no entry {name} under {section}")
        for name in declared - cited:
            yield Defect("report", round_["id"], f"no comment cites {name} of {section}")


def _changes(
    graph: RecordGraph, round_: Record, points: dict[Point, Record], omitted: set[Point]
) -> Defects:
    """Yield the defects of the changes and of the arguments against any change."""
    where = round_["id"]
    requests_changes = _venue(graph, round_)["requests_changes"]
    changed = {unit_of(a) for c in round_.get("changes", []) for a in c.get("findings", [])}
    fixed = {unit_of(entry["finding"]) for entry in round_.get("without_remedy", [])}
    if not requests_changes and ("changes" in round_ or fixed):
        yield Defect("terms", where, "the venue requests no changes")
    for unit in changed & fixed:
        text = f"{unit.name} has a change and an argument against any change"
        yield Defect("contradiction", where, text)
    for unit in (changed | fixed) & {point.unit for point in omitted}:
        text = f"{unit.name} has a change or an argument, but is omitted"
        yield Defect("contradiction", where, text)
    classes = severities(graph, round_)
    for unit in (changed | fixed) - set(classes):
        yield Defect("report", where, f"{unit.name} is not an open finding")
    for unit, severity in classes.items():
        point = Point("finding", *unit)
        defect = points[point]["criterion_status"] == "not-met"
        if requests_changes and defect and severity == "none" and point not in omitted:
            yield Defect("severity", where, f"{unit.name} has neither a change nor an argument")


# --- Notes ----------------------------------------------------------------------------------------


def notes(graph: RecordGraph) -> Defects:
    """Yield the minor findings that nevertheless weaken a claim."""
    for round_ in graph.of("round"):
        points = graph.open_points(graph.get(round_["appraisal"]))
        for unit, severity in severities(graph, round_).items():
            if severity == "minor" and points[Point("finding", *unit)]["consequence"]["weakened"]:
                text = f"{unit.name} removes a support, but is only minor"
                yield Defect("severity", round_["id"], text)
