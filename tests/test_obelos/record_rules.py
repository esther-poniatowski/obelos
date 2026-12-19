"""Rules that a schema cannot state, because they relate several records or several fields.

Each message starts with the label of its rule, followed by the record concerned.
"""

from collections import Counter
from collections.abc import Iterable, Iterator
from typing import Any

from .record_graph import Point, Record, RecordGraph, Unit, is_open, point_of, unit_of
from .schema_validation import DOCUMENTS, errors

RULES = {
    "schema": "A record satisfies the schema of its type.",
    "unique": "An identifier or a key names one item.",
    "reference": "An address names an existing record and an existing unit.",
    "passage": "A cited passage is declared by the source of the record.",
    "version": "The versions, the synopses and the appraisals of one work agree.",
    "finding": "A finding cited by its name alone belongs to the same file.",
    "criterion": "A criterion belongs to the mandate, and a grade to its scale.",
    "weakened": "A weakened part of a synopsis is a main claim or a contribution.",
    "result": "The result of a criterion cites each open finding under this criterion.",
    "follow-up": "Each point left open by the previous appraisal has a status.",
    "status": "The status of a point agrees with the findings that justify it.",
    "rounds": "The appraisals of two rounds of one assignment are linked.",
    "terms": "A round respects the instructions of the venue.",
    "form": "The answers match the report form.",
    "comment": "A comment cites changes and requests of its round.",
    "report": "Each open point is shown or omitted with a reason.",
    "hidden": "The authors can read each criticism and each question.",
    "severity": "A defect has a change or an argument against any change.",
    "contradiction": "Two entries of a round do not exclude each other.",
}

Messages = Iterator[str]


def check(records: Iterable[Record]) -> list[str]:
    """Return the messages of every rule that the records violate.

    The later rules read through the addresses, so they apply only when the schemas and the
    addresses are correct.
    """
    graph = RecordGraph(records)
    for stage in (_schemas, _references, _relations):
        messages = sorted(set(stage(graph)))
        if messages:
            return messages
    return []


def notes(records: Iterable[Record]) -> list[str]:
    """Return the points that deserve a second reading, although no rule is violated."""
    graph = RecordGraph(records)
    return sorted({*_dropped_claims(graph), *_lost_supports(graph)})


# --- Each record alone ----------------------------------------------------------------------------


def _kind(record: Record) -> str | None:
    owner, name = record["_schema"].removesuffix("@1").split(":")
    return name if owner == "obelos" else None


def _unique_keys(schema: Any) -> Iterator[tuple[str, str]]:
    """Yield each list that a schema restricts by the rule unique-by, with the key of the rule."""
    if isinstance(schema, dict):
        for name, definition in schema.get("properties", {}).items():
            if isinstance(definition, dict):
                for rule in definition.get("x-rules", []):
                    yield name, rule["key"]
        for value in schema.values():
            yield from _unique_keys(value)
    elif isinstance(schema, list):
        for value in schema:
            yield from _unique_keys(value)


def _nodes(node: Any, path: tuple[str, ...] = ()) -> Iterator[tuple[tuple[str, ...], Any]]:
    """Yield every value of a record with the names of the fields that lead to it."""
    yield path, node
    if isinstance(node, dict):
        for name, value in node.items():
            yield from _nodes(value, (*path, name))
    elif isinstance(node, list):
        for value in node:
            yield from _nodes(value, path)


def _value(item: Record, key: str) -> Any:
    value: Any = item
    for name in key.split("."):
        value = value.get(name) if isinstance(value, dict) else None
    return value


def _repeated(values: Iterable[Any]) -> list[Any]:
    return [value for value, count in Counter(values).items() if count > 1]


def _schemas(graph: RecordGraph) -> Messages:
    for record in graph.records.values():
        kind = _kind(record)
        if kind is None:
            continue
        for error in errors(kind, record):
            yield f"schema: {record['id']}: {error}"
        keys = dict(_unique_keys(DOCUMENTS[kind]))
        for path, node in _nodes(record):
            entries = isinstance(node, list) and all(isinstance(item, dict) for item in node)
            if entries and path and path[-1] in keys:
                for value in _repeated(_value(item, keys[path[-1]]) for item in node):
                    yield f"unique: {record['id']}: two items of {path[-1]} are named {value}"


# --- Addresses and names --------------------------------------------------------------------------


def _is_address(node: Any) -> bool:
    return isinstance(node, dict) and "id" in node and set(node) <= {"id", "unit"}


def _unit_names(record: Record) -> set[str]:
    return {
        node["id"]
        for path, node in _nodes(record)
        if path and isinstance(node, dict) and "id" in node and not _is_address(node)
    }


def _references(graph: RecordGraph) -> Messages:
    for record in graph.records.values():
        for path, node in _nodes(record):
            if path and _is_address(node):
                target = graph.records.get(node["id"])
                if target is None or ("unit" in node and node["unit"] not in _unit_names(target)):
                    yield f"reference: {record['id']}: {node} does not exist"


def _source(graph: RecordGraph, record: Record) -> Record | None:
    """Return the source whose passages a record cites by their names."""
    kind = _kind(record)
    if kind == "source":
        return record
    if kind == "round":
        record = graph.get(record["appraisal"])
    elif kind == "appraisal":
        record = graph.main_file(record)
    return graph.get(record["source"]) if "source" in record else None


def _passages(graph: RecordGraph) -> Messages:
    for record in graph.records.values():
        source = _source(graph, record)
        declared = {passage["id"] for passage in (source or {}).get("passages", [])}
        for path, node in _nodes(record):
            if path and path[-1] in ("passage", "container") and node not in declared:
                yield f"passage: {record['id']}: the source does not declare {node}"


# --- Versions -------------------------------------------------------------------------------------


def _versions(graph: RecordGraph) -> Messages:
    synopses = graph.of("synopsis")
    for source in _repeated(synopsis["source"]["id"] for synopsis in synopses):
        yield f"version: {source}: two synopses state this version"
    for synopsis in synopses:
        source = graph.get(synopsis["source"])
        earlier = graph.statement(graph.get(source["previous"])) if "previous" in source else {}
        for name in set(synopsis.get("dropped", [])) - set(earlier):
            yield f"version: {synopsis['id']}: no earlier version states the dropped part {name}"
    for appraisal in graph.of("appraisal"):
        if "previous" in appraisal:
            previous = graph.get(appraisal["previous"])["source"]["id"]
            if previous not in graph.versions(graph.get(appraisal["source"])):
                yield f"version: {appraisal['id']}: the previous appraisal concerns another work"


# --- Appraisals -----------------------------------------------------------------------------------


def _relations(graph: RecordGraph) -> Messages:
    yield from _passages(graph)
    yield from _versions(graph)
    for appraisal in graph.of("appraisal"):
        yield from _file(graph, appraisal)
        if "part_of" not in appraisal:
            yield from _identifiers(graph, appraisal)
            yield from _carried_points(graph, appraisal)
            yield from _results(graph, appraisal)
    for round_ in graph.of("round"):
        yield from _succession(graph, round_)
        yield from _form(graph, round_)
        yield from _report(graph, round_)


def _file(graph: RecordGraph, file: Record) -> Messages:
    """Check the findings of one file, and the entries that cite them by their names."""
    findings = {finding["id"]: finding for finding in file.get("findings", [])}
    main = graph.main_file(file)
    selected = {entry["criterion"]["unit"] for entry in graph.get(main["mandate"])["criteria"]}
    stated = graph.statement(graph.get(main["source"]))
    for section in ("concerns", "questions", "results", "follow_up"):
        for item in file.get(section, []):
            for name in set(item.get("findings", [])) - set(findings):
                yield f"finding: {file['id']}: {name} is not a finding of this file"
    for finding in findings.values():
        if finding["criterion"] not in selected:
            yield f"criterion: {file['id']}: the mandate does not select {finding['criterion']}"
        for unit in _weakened_parts(graph, finding):
            part = stated.get(unit.name)
            if part is None or part.synopsis != unit.record or part.section == "approach":
                yield f"weakened: {file['id']}: {unit.name} is not a claim of this version"
    for entry in file.get("follow_up", []):
        yield from _status(file, entry, findings)


def _weakened_parts(graph: RecordGraph, finding: Record) -> list[Unit]:
    """Return the parts of synopses that a finding weakens."""
    targets = finding.get("consequence", {}).get("weakened", [])
    addresses = [target["element"] for target in targets if "element" in target]
    return [unit_of(a) for a in addresses if _kind(graph.get(a)) == "synopsis"]


def _status(file: Record, entry: Record, findings: dict[str, Record]) -> Messages:
    cited = [findings[name] for name in entry.get("findings", []) if name in findings]
    if not cited:
        return
    point = point_of(entry)
    name = point.name if point else "the comment"
    some_open = any(is_open(finding) for finding in cited)
    if entry["status"] in ("partly-resolved", "unresolved") and not some_open:
        yield f"status: {file['id']}: {name} stays open, but no cited finding is open"
    # An answer or a check can settle a question or a concern by establishing a defect.
    closes_a_judgment = point is None or point.kind == "finding"
    if entry["status"] in ("resolved", "withdrawn") and closes_a_judgment and some_open:
        yield f"status: {file['id']}: {name} is closed, but a cited finding is open"


def _identifiers(graph: RecordGraph, appraisal: Record) -> Messages:
    names = [
        item["id"]
        for file in graph.files(appraisal)
        for section in ("concerns", "questions", "findings")
        for item in file.get(section, [])
    ]
    for name in _repeated(names):
        yield f"unique: {appraisal['id']}: two units of the appraisal are named {name}"


def _carried_points(graph: RecordGraph, appraisal: Record) -> Messages:
    if "previous" in appraisal:
        earlier = graph.open_points(graph.get(appraisal["previous"]))
        for point in earlier.keys() - graph.follow_up(appraisal).keys():
            yield f"follow-up: {appraisal['id']}: the {point.kind} {point.name} has no status"


def _results(graph: RecordGraph, appraisal: Record) -> Messages:
    selected = {
        entry["criterion"]["unit"]: criterion
        for entry in graph.get(appraisal["mandate"])["criteria"]
        for criterion in graph.get(entry["criterion"])["criteria"]
        if criterion["id"] == entry["criterion"]["unit"]
    }
    results = {result["criterion"]: result for result in appraisal.get("results", [])}
    for name, result in results.items():
        if name not in selected:
            yield f"criterion: {appraisal['id']}: the mandate does not select {name}"
            continue
        grades = {step["grade"] for step in selected[name].get("scale", [])}
        if "grade" in result and result["grade"] not in grades:
            yield f"criterion: {appraisal['id']}: {name} has no grade {result['grade']}"
    for point, finding in graph.open_points(appraisal).items():
        if point.kind != "finding":
            continue
        result = results.get(finding["criterion"], {})
        cited = {Unit(appraisal["id"], name) for name in result.get("findings", [])}
        cited |= {unit_of(address) for address in result.get("linked_findings", [])}
        where = f"result: {appraisal['id']}: {finding['criterion']}"
        if point.unit not in cited:
            yield f"{where} does not cite the open finding {point.name}"
        elif result.get("criterion_status") == "met" and "reason" not in result:
            yield f"{where} is met against {point.name} without a reason"


# --- Rounds ---------------------------------------------------------------------------------------


def _venue(graph: RecordGraph, round_: Record) -> Record:
    return graph.get(graph.get(round_["assignment"])["venue"])


def _succession(graph: RecordGraph, round_: Record) -> Messages:
    appraisal = graph.get(round_["appraisal"])
    if _venue(graph, round_).get("earlier_reviews") == "ignore":
        if "previous" in appraisal or any("follow_up" in f for f in graph.files(appraisal)):
            yield f"terms: {round_['id']}: the venue excludes earlier reviews"
        return
    for other in graph.of("round"):
        if other["id"] == round_["id"] or other["assignment"] != round_["assignment"]:
            continue
        compared = graph.get(other["appraisal"])
        linked = compared["id"] in graph.ancestors(appraisal)
        if not linked and appraisal["id"] not in graph.ancestors(compared):
            yield f"rounds: {round_['id']}: no link leads to the appraisal of {other['id']}"


def _form(graph: RecordGraph, round_: Record) -> Messages:
    form = {field["id"]: field for field in _venue(graph, round_)["report_form"]}
    answers = {answer["field"]: answer for answer in round_.get("answers", [])}
    results = graph.get(round_["appraisal"]).get("results", [])
    graded = {result["criterion"] for result in results if "grade" in result}
    for name, answer in answers.items():
        field = form.get(name)
        if field is None:
            yield f"form: {round_['id']}: the form has no field {name}"
        elif "criterion" in field:
            yield f"form: {round_['id']}: {name} receives the grade of {field['criterion']}"
        elif "options" in field and answer.get("option") not in field["options"]:
            yield f"form: {round_['id']}: {name} requires one of its options"
        elif "options" not in field and "option" in answer:
            yield f"form: {round_['id']}: {name} has no options"
    for name, field in form.items():
        complete = field["criterion"] in graded if "criterion" in field else name in answers
        if field.get("mandatory") and not complete:
            yield f"form: {round_['id']}: the mandatory field {name} has no answer"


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
    return {
        Point("question", file["id"], question["id"])
        for file in graph.files(appraisal)
        for question in file.get("questions", [])
        if question["status"] == "open" and question["addressee"] == "authors"
    }


def _report(graph: RecordGraph, round_: Record) -> Messages:
    where = round_["id"]
    appraisal = graph.get(round_["appraisal"])
    points = graph.open_points(appraisal)
    expected = set(points) | _questions_to_the_authors(graph, appraisal)
    to_authors, to_others = _shown(graph, round_)
    omitted = {point for entry in round_.get("omitted", []) if (point := point_of(entry))}
    for point in expected - to_authors - to_others - omitted:
        yield f"report: {where}: the {point.kind} {point.name} is neither shown nor omitted"
    for point in expected & to_others - to_authors:
        yield f"hidden: {where}: the authors cannot read the {point.kind} {point.name}"
    for point in omitted - expected:
        yield f"report: {where}: the omitted {point.kind} {point.name} is not open"
    for point in omitted & (to_authors | to_others):
        yield f"contradiction: {where}: {point.name} is both shown and omitted"
    yield from _comments(round_)
    yield from _changes(graph, round_, points, omitted)


def _comments(round_: Record) -> Messages:
    comments = [c for answer in round_.get("answers", []) for c in answer.get("comments", [])]
    for section in ("changes", "requests"):
        declared = {item["id"] for item in round_.get(section, [])}
        cited = {name for comment in comments for name in comment.get(section, [])}
        for name in cited - declared:
            yield f"comment: {round_['id']}: the round has no entry {name} under {section}"
        for name in declared - cited:
            yield f"report: {round_['id']}: no comment cites {name} of {section}"


def _changes(
    graph: RecordGraph, round_: Record, points: dict[Point, Record], omitted: set[Point]
) -> Messages:
    where = round_["id"]
    requests_changes = _venue(graph, round_)["requests_changes"]
    changed = {unit_of(a) for c in round_.get("changes", []) for a in c.get("findings", [])}
    fixed = {unit_of(entry["finding"]) for entry in round_.get("without_remedy", [])}
    if not requests_changes and ("changes" in round_ or fixed):
        yield f"terms: {where}: the venue requests no changes"
    for unit in changed & fixed:
        yield f"contradiction: {where}: {unit.name} has a change and an argument against any change"
    for unit in (changed | fixed) & {point.unit for point in omitted}:
        yield f"contradiction: {where}: {unit.name} has a change or an argument, but is omitted"
    severities = graph.severities(round_)
    for unit in (changed | fixed) - set(severities):
        yield f"report: {where}: {unit.name} is not an open finding"
    for unit, severity in severities.items():
        point = Point("finding", *unit)
        defect = points[point]["criterion_status"] == "not-met"
        if requests_changes and defect and severity == "none" and point not in omitted:
            yield f"severity: {where}: {unit.name} has neither a change nor an argument"


# --- Notes ----------------------------------------------------------------------------------------


def _dropped_claims(graph: RecordGraph) -> Messages:
    for appraisal in graph.of("appraisal"):
        if "part_of" in appraisal:
            continue
        stated = graph.statement(graph.get(appraisal["source"]))
        for point, content in graph.open_points(appraisal).items():
            parts = _weakened_parts(graph, content)
            if parts and not any(unit.name in stated for unit in parts):
                yield f"{appraisal['id']}: {point.name} weakens only claims dropped by this version"


def _lost_supports(graph: RecordGraph) -> Messages:
    for round_ in graph.of("round"):
        points = graph.open_points(graph.get(round_["appraisal"]))
        for unit, severity in graph.severities(round_).items():
            if severity == "minor" and points[Point("finding", *unit)]["consequence"]["weakened"]:
                yield f"{round_['id']}: {unit.name} removes a support, but is only minor"
