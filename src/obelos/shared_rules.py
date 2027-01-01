"""Rules of the shared records that a schema cannot state, because they relate several fields.

The rules apply in three stages: the addresses, the history of the records, and their relations.
Each stage reads through the links that the preceding one has checked.
"""

from collections import Counter
from collections.abc import Iterable, Iterator
from typing import Any

from anagraphe_read import Target

from .citations import cited_finding, cited_work, citations, texts, work_citations
from .record_graph import STATEMENTS, RecordGraph, StatedPart, Unit, is_open, unit_of
from .records import Defect, Record, affected, contract_of
from .schemas import admits, contracts, links

RULES = {
    "reference": "An address names an existing record of the expected type, and an existing unit.",
    "type": "A link under findings names a finding, and a link under questions names a question.",
    "main-file": "A later appraisal and a part file name the main file of an appraisal.",
    "passage": "A cited passage is declared by the source of the record.",
    "version": "The versions, their statements and the appraisals of one work agree.",
    "component": "A component of an approach uses other components of the same version.",
    "finding": "A finding cited by its name alone belongs to the same file.",
    "question": "A finding depends on open questions of the same file.",
    "criterion": "A criterion belongs to the mandate and applies to the target, and a grade belongs to its scale.",
    "prior-work": "A finding that a criterion on earlier work is not met cites another work.",
    "affected": "An affected part of a statement is a main claim or a contribution.",
    "result": "The result of a criterion cites each open finding under it, a partial result cites a finding met and a finding not met, and a status met or not met agrees with the grade and the threshold of the mandate.",
    "follow-up": "Each point left open by the previous appraisal has a status.",
    "status": "The status of a point agrees with the findings that justify it.",
    "overview": "An overview entry judges a part of the statement of its version, or the work.",
    "citation": "An inline citation names one finding of the appraisal, or of the record that it names, or one work that the appraisal cites.",
}

Defects = Iterator[Defect]


def relation_defects(graph: RecordGraph) -> Defects:
    """Yield the defects of the passages, the versions, the mandates and the appraisals."""
    yield from _passages(graph)
    yield from _versions(graph)
    yield from _statements(graph)
    for mandate in graph.of("mandate"):
        yield from _thresholds(graph, mandate)
    for appraisal in graph.of("appraisal"):
        yield from _file(graph, appraisal)
        yield from citation_defects(graph, appraisal, graph.main_file(appraisal))
        if "part_of" not in appraisal:
            yield from _identifiers(graph, appraisal)
            yield from _carried_points(graph, appraisal)
            yield from _results(graph, appraisal)
            yield from _overview(graph, appraisal)


def citation_defects(graph: RecordGraph, record: Record, appraisal: Record) -> Defects:
    """Yield the inline citations of a record that name no finding or no work, or several.

    The target `#name` of a citation, and the target `#work:name` of a cited work, resolve in the
    appraisal given, by its main file.
    """
    for text in texts(record):
        for cited_record, name in citations(text):
            found = cited_finding(graph, appraisal, cited_record, name)
            if isinstance(found, str):
                yield Defect("citation", record["id"], found)
        for cited_record, name in work_citations(text):
            work = cited_work(graph, appraisal, cited_record, name)
            if isinstance(work, str):
                yield Defect("citation", record["id"], work)


def repeated(values: Iterable[str]) -> list[str]:
    """Return the values that occur several times."""
    return [value for value, count in Counter(values).items() if count > 1]


# --- Addresses ------------------------------------------------------------------------------------


def _nodes(node: Any, name: str = "") -> Iterator[tuple[str, Any]]:
    """Yield every value below a node, with the name of the field that holds it."""
    if isinstance(node, dict):
        for key, value in node.items():
            yield key, value
            yield from _nodes(value, key)
    elif isinstance(node, list):
        for value in node:
            yield name, value
            yield from _nodes(value, name)


def _units(record: Record) -> list[str]:
    """Return the identifiers declared inside a record, without those of the addresses."""
    if contract_of(record).startswith("logismos:"):
        # A graph-backed consequence can consist of its identifier alone.
        units = [
            item["id"]
            for group in (
                "claims",
                "reasonings",
                "objects",
                "posits",
                "moves",
                "segments",
                "consequences",
                "interpretations",
                "subordinate",
                "observations",
            )
            for item in record.get(group, [])
            if isinstance(item, dict) and "id" in item
        ]
        units.extend(
            support["id"]
            for claim in record.get("claims", [])
            for support in claim.get("supports", [])
            if "id" in support
        )
        units.extend(slot["symbol"] for slot in record.get("slots", []) if "symbol" in slot)
        if isinstance(record.get("sought"), dict) and "id" in record["sought"]:
            units.append(record["sought"]["id"])
        return units
    return [
        node["id"]
        for _, node in _nodes(record)
        if isinstance(node, dict) and "id" in node and not set(node) <= {"repository", "id", "unit"}
    ]


def _claim_target(record: Record, unit: str) -> bool:
    """Distinguish a claim or a derived result from a support or a proof step."""
    family = contract_of(record).split("@")[0]
    claim_families = ("logismos:claims", "logismos:argument", "logismos:argument-graph")
    group = "claims" if family in claim_families else "consequences"
    return any(item.get("id") == unit for item in record.get(group, []))


def _premise_of(reasoning: Record, graph_id: str, premise: Record) -> bool:
    """Match a premise use by address, independent of list order and annotations."""
    selected = Target.parse(premise)
    for entry in reasoning.get("premises", []):
        reference = entry.get("premise", entry) if isinstance(entry, dict) else entry
        if isinstance(reference, str):
            target = Target(id=graph_id, unit=reference)
        elif isinstance(reference, dict):
            target = Target.parse(reference)
        else:
            continue
        if selected == target:
            return True
    return False


def _argument_target_defects(graph: RecordGraph, record: Record) -> Defects:
    """Check the kind required by a claim citation or a premise-specific appraisal target."""
    claims = [entry["claim"] for entry in record.get("main_claims", []) if "claim" in entry]
    for finding in record.get("findings", []):
        if "rejected" in finding and not any(graph.rejection_graphs(record, finding["rejected"])):
            yield Defect(
                "type",
                record["id"],
                f"{finding['rejected']['unit']} is not a premise or reasoning of the selected argument",
            )
        for row in finding["target"].get("claims", []):
            claims.append(row["claim"])
        for target in affected(finding) or []:
            if "element" in target:
                claims.append(target["element"])
            if "premise" in target:
                yield Defect("type", record["id"], "an affected claim cannot select a premise use")
    for address in claims:
        source = graph.records.get(address["id"])
        if source is not None and contract_of(source).startswith("logismos:"):
            if not _claim_target(source, address["unit"]):
                yield Defect(
                    "type", record["id"], f"{address['unit']} is not a claim or derived result"
                )
    for key, target in _nodes(record):
        if key != "target" or not isinstance(target, dict) or "premise" not in target:
            continue
        element = target["element"]
        source = graph.records.get(element["id"])
        if source is None or contract_of(source).split("@")[0] != "logismos:argument-graph":
            yield Defect("type", record["id"], "a premise use requires a graph reasoning")
            continue
        reasoning = next(
            (item for item in source.get("reasonings", []) if item.get("id") == element["unit"]),
            None,
        )
        if reasoning is None:
            yield Defect("type", record["id"], f"{element['unit']} is not a reasoning")
        elif not _premise_of(reasoning, source["id"], target["premise"]):
            label = target["premise"]["unit"]
            yield Defect("type", record["id"], f"{label} is not a premise of {element['unit']}")


def address_defects(graph: RecordGraph) -> Defects:
    """Yield the addresses that name no record read, a record of another type, or no unit."""
    for record in graph.records.values():
        if contract_of(record) not in contracts():
            continue
        yield from _argument_target_defects(graph, record)
        for address, admitted in links(record):
            name = address["id"]
            target = graph.records.get(name)
            if target is None:
                yield Defect("reference", record["id"], f"no file read holds the record {name}")
            elif not admits(admitted, contract_of(target)):
                expected = " or ".join(admitted)
                text = f"{name} is a record {contract_of(target)}, not {expected}"
                yield Defect("reference", record["id"], text)
            elif "unit" in address and address["unit"] not in _units(target):
                text = f"the record {name} has no unit {address["unit"]}"
                yield Defect("reference", record["id"], text)


def type_defects(
    graph: RecordGraph, record: Record, addresses: Iterable[Record], expected: str
) -> Defects:
    """Yield the addresses that name a unit of another type than the expected one.

    An address without any unit belongs to the rule `reference`.
    """
    for address in addresses:
        kind = graph.kind(address)
        if kind not in (None, expected):
            text = f"{address["unit"]} is a {kind}, not a {expected}"
            yield Defect("type", record["id"], text)


def linked_finding_defects(graph: RecordGraph) -> Defects:
    """Yield the results and the overview entries that cite under `linked_findings` another unit."""
    for appraisal in graph.of("appraisal"):
        for entry in [*appraisal.get("criterion_results", []), *appraisal.get("overview", [])]:
            yield from type_defects(graph, appraisal, entry.get("linked_findings", []), "finding")


# --- History --------------------------------------------------------------------------------------


def history_defects(graph: RecordGraph) -> Defects:
    """Yield the chains of versions that never end, and the links to a part file."""
    for record in [*graph.of("source"), *graph.of("appraisal")]:
        if _returns_to_itself(graph, record):
            yield Defect("version", record["id"], "the chain of previous records returns to it")
    for appraisal in graph.of("appraisal"):
        for field in ("part_of", "previous"):
            if field in appraisal and "part_of" in graph.get(appraisal[field]):
                text = f"{field} names the part file {appraisal[field]["id"]}"
                yield Defect("main-file", appraisal["id"], text)


def _returns_to_itself(graph: RecordGraph, record: Record) -> bool:
    """Return whether the predecessors of a record lead to this record."""
    seen = set()
    current = record
    while "previous" in current and current["id"] not in seen:
        seen.add(current["id"])
        current = graph.get(current["previous"])
        if current["id"] == record["id"]:
            return True
    return False


# --- Passages -------------------------------------------------------------------------------------


def undeclared_passages(record: Record, source: Record) -> Defects:
    """Yield the passages that a record cites and that its source does not declare."""
    declared = {passage["id"] for passage in source.get("passages", [])}
    for field, node in _nodes(record):
        # A list of passages is skipped: `_nodes` yields each of its items under the same field.
        if field in ("passage", "container") and isinstance(node, str) and node not in declared:
            yield Defect("passage", record["id"], f"the source does not declare {node}")


def _passages(graph: RecordGraph) -> Defects:
    """Yield the undeclared passages of the sources, their statements and the appraisals."""
    for source in graph.of("source"):
        yield from undeclared_passages(source, source)
    for kind in STATEMENTS:
        for record in graph.of(kind):
            yield from undeclared_passages(record, graph.get(record["source"]))
    for appraisal in graph.of("appraisal"):
        source = graph.get(graph.main_file(appraisal)["source"])
        yield from undeclared_passages(appraisal, source)


# --- Versions -------------------------------------------------------------------------------------


def _versions(graph: RecordGraph) -> Defects:
    """Yield the disagreements between the versions, their statements and the appraisals."""
    for kind in STATEMENTS:
        records = graph.of(kind)
        for identifier in repeated(record["source"]["id"] for record in records):
            yield Defect("version", identifier, f"several records {kind} state this version")
        for record in records:
            source = graph.get(record["source"])
            previous = graph.get(source["previous"]) if "previous" in source else None
            earlier = graph.statement(previous, kind) if previous else {}
            for name in set(record.get("dropped", [])) - set(earlier):
                text = f"no earlier version states the dropped part {name}"
                yield Defect("version", record["id"], text)
    for appraisal in graph.of("appraisal"):
        if "previous" in appraisal:
            previous = graph.get(appraisal["previous"])["source"]["id"]
            if previous not in graph.versions(graph.get(appraisal["source"])):
                yield Defect(
                    "version", appraisal["id"], "the previous appraisal concerns another work"
                )


# --- Statements -----------------------------------------------------------------------------------


def _statements(graph: RecordGraph) -> Defects:
    """Yield the repeated names of the statements, and the components used but not stated."""
    for kind in STATEMENTS:
        for record in graph.of(kind):
            for name in repeated(_units(record)):
                yield Defect("unique", record["id"], f"two parts of the record are named {name}")
    for approach in graph.of("approach"):
        stated = graph.statement(graph.get(approach["source"]), "approach")
        for name, part in stated.items():
            for used in part.content.get("uses", []):
                if used == name or used not in stated:
                    text = f"{name} uses {used}, which is not another component of this version"
                    yield Defect("component", approach["id"], text)


# --- Appraisals -----------------------------------------------------------------------------------


def _support_types(graph: RecordGraph, appraisal: Record, element: Record) -> set[str]:
    """Read the named support or the positive supports of the named claim.

    A passage alone, an untyped support or a proof step without a recorded
    method leaves applicability to the evaluator.
    """
    record = graph.get(element)
    unit = element["unit"]
    family = contract_of(record).split("@")[0]
    if family == "logismos:claims":
        return {
            reasoning["method"]
            for _, reasoning in graph.supporting_reasonings(element, appraisal)
            if "method" in reasoning
        }
    if family == "logismos:argument":
        for claim in record["claims"]:
            supports = claim.get("supports", [])
            if claim.get("id") == unit:
                return {s["type"] for s in supports if "type" in s}
            for support in supports:
                if support.get("id") == unit and "type" in support:
                    return {support["type"]}
    if family == "logismos:argument-graph":
        types = set()
        for reasoning in record["reasonings"]:
            if reasoning["relation"] != "supports" or "method" not in reasoning:
                continue
            if reasoning["id"] == unit:
                return {reasoning["method"]}
            conclusion = reasoning["conclusion"]
            if isinstance(conclusion, str):
                conclusion = {"id": record["id"], "unit": conclusion}
            if Target.parse(conclusion) == Target(id=record["id"], unit=unit):
                types.add(reasoning["method"])
        return types
    return set()


def _file(graph: RecordGraph, file: Record) -> Defects:
    """Check the findings of one file, and the entries that cite them by their names."""
    findings = {finding["id"]: finding for finding in file.get("findings", [])}
    main = graph.main_file(file)
    selected = mandate_criteria(graph, graph.get(main["mandate"]))
    stated = graph.statement(graph.get(main["source"]), "synopsis")
    for section in ("concerns", "questions", "criterion_results", "overview", "follow_up"):
        for item in file.get(section, []):
            for name in set(item.get("findings", [])) - set(findings):
                yield Defect("finding", file["id"], f"{name} is not a finding of this file")
    open_questions = {q["id"] for q in file.get("questions", []) if q["status"] == "open"}
    for finding in findings.values():
        for name in set(finding.get("questions", [])) - open_questions:
            text = f"{finding["id"]} depends on {name}, which is not an open question of this file"
            yield Defect("question", file["id"], text)
        if finding["criterion"] not in selected:
            text = f"the mandate does not select {finding["criterion"]}"
            yield Defect("criterion", file["id"], text)
        else:
            target = finding["target"]
            elements = [row["claim"] for row in target.get("claims", [])]
            if "element" in target:
                elements.append(target["element"])
            required = selected[finding["criterion"]]["object"].get("support_types")
            for element in elements if required else ():
                actual = _support_types(graph, main, element)
                if actual and actual.isdisjoint(required):
                    text = (
                        f"{finding['criterion']} requires {', '.join(required)} support, "
                        f"but {element['unit']} has {', '.join(sorted(actual))} support"
                    )
                    yield Defect("criterion", file["id"], text)
        if finding["criterion"] in selected and _lacks_prior_work(
            selected[finding["criterion"]], finding
        ):
            text = f"{finding['id']} finds {finding['criterion']} not met, but cites no other work"
            yield Defect("prior-work", file["id"], text)
        for unit in affected_parts(graph, finding):
            part = stated.get(unit.name)
            if part is None or part.record != unit.record:
                yield Defect("affected", file["id"], f"{unit.name} is not a claim of this version")
    for entry in file.get("follow_up", []):
        yield from _status(graph, file, entry, findings)


def _lacks_prior_work(criterion: Record, finding: Record) -> bool:
    """Return whether an unmet criterion on earlier work has no reason against that cites a work."""
    if not criterion.get("cites_prior_work") or finding["criterion_status"] != "not-met":
        return False
    return not any(
        "work" in evidence
        for reason in finding["reasons"]
        if reason["stance"] == "against"
        for evidence in reason["evidence"]
    )


def affected_parts(graph: RecordGraph, finding: Record) -> list[Unit]:
    """Return the parts of the statements of a work, of any major, that a finding affects."""
    addresses = [target["element"] for target in affected(finding) or [] if "element" in target]
    statements = {f"obelos:{kind}" for kind in STATEMENTS}
    return [unit_of(a) for a in addresses if contract_of(graph.get(a)).split("@")[0] in statements]


def _status(
    graph: RecordGraph, file: Record, entry: Record, findings: dict[str, Record]
) -> Defects:
    """Yield the disagreements between the status of a point and the findings cited for it."""
    cited = [findings[name] for name in entry.get("findings", []) if name in findings]
    if not cited:
        return
    point = graph.point(entry)
    name = point.name if point else "the comment"
    some_open = any(is_open(finding) for finding in cited)
    if entry["status"] in ("partly-addressed", "not-addressed") and not some_open:
        yield Defect("status", file["id"], f"{name} stays open, but no cited finding is open")
    # An answer or a check can settle a question or a concern by establishing a defect.
    closes_a_judgment = point is None or point.kind == "finding"
    if entry["status"] in ("addressed", "withdrawn") and closes_a_judgment and some_open:
        yield Defect("status", file["id"], f"{name} is closed, but a cited finding is open")


def mandate_criteria(graph: RecordGraph, mandate: Record) -> dict[str, Record]:
    """Return the definitions of the criteria that a mandate selects, by identifier."""
    return {
        entry["criterion"]["unit"]: criterion
        for entry in mandate["criteria"]
        for criterion in graph.get(entry["criterion"])["criteria"]
        if criterion["id"] == entry["criterion"]["unit"]
    }


def _grades(criterion: Record) -> set[str]:
    """Return the grades on the scale of a criterion."""
    return {step["grade"] for step in criterion.get("scale", [])}


def _thresholds(graph: RecordGraph, mandate: Record) -> Defects:
    """Yield the thresholds absent from the scale of their criterion."""
    selected = mandate_criteria(graph, mandate)
    for entry in mandate["criteria"]:
        name = entry["criterion"]["unit"]
        grade = entry.get("threshold")
        if grade is not None and name in selected and grade not in _grades(selected[name]):
            yield Defect("criterion", mandate["id"], f"{name} has no grade {grade}")


def _identifiers(graph: RecordGraph, appraisal: Record) -> Defects:
    """Yield the names that several units of one appraisal share."""
    names = [
        item["id"]
        for file in graph.files(appraisal)
        for section in ("concerns", "questions", "findings")
        for item in file.get(section, [])
    ]
    for name in repeated(names):
        yield Defect("unique", appraisal["id"], f"two units of the appraisal are named {name}")


def _carried_points(graph: RecordGraph, appraisal: Record) -> Defects:
    """Yield the points left open by the previous appraisal that receive no status."""
    if "previous" in appraisal:
        earlier = graph.open_points(graph.get(appraisal["previous"]))
        for point in earlier.keys() - graph.follow_up(appraisal).keys():
            yield Defect(
                "follow-up", appraisal["id"], f"the {point.kind} {point.name} has no status"
            )


def _overview(graph: RecordGraph, appraisal: Record) -> Defects:
    """Yield the overview entries that judge a part absent from the statement of the version."""
    stated = graph.statement(graph.get(appraisal["source"]), "synopsis")
    for entry in appraisal.get("overview", []):
        element = entry["target"].get("element")
        if element is None:
            continue
        part = stated.get(element["unit"])
        if part is None or part.record != element["id"]:
            text = f"{entry["id"]} judges {element["unit"]}, which is not a part of this version"
            yield Defect("overview", appraisal["id"], text)


def _cited_statuses(graph: RecordGraph, appraisal: Record, result: Record) -> set[str]:
    """Return the statuses of the findings that a criterion result cites, in every file."""
    units = {Unit(appraisal["id"], name) for name in result.get("findings", [])}
    units |= {unit_of(address) for address in result.get("linked_findings", [])}
    return {
        finding["criterion_status"]
        for unit in units
        for finding in graph.records.get(unit.record, {}).get("findings", [])
        if finding["id"] == unit.name
    }


def _results(graph: RecordGraph, appraisal: Record) -> Defects:
    """Yield the results outside the mandate, and the open findings that no result cites."""
    mandate = graph.get(appraisal["mandate"])
    selected = mandate_criteria(graph, mandate)
    thresholds = {
        entry["criterion"]["unit"]: entry["threshold"]
        for entry in mandate["criteria"]
        if "threshold" in entry
    }
    results = {result["criterion"]: result for result in appraisal.get("criterion_results", [])}
    for name, result in results.items():
        if name not in selected:
            yield Defect("criterion", appraisal["id"], f"the mandate does not select {name}")
            continue
        if "grade" in result and result["grade"] not in _grades(selected[name]):
            yield Defect("criterion", appraisal["id"], f"{name} has no grade {result["grade"]}")
        if result.get("criterion_status") == "partly-met" and not {"met", "not-met"} <= (
            _cited_statuses(graph, appraisal, result)
        ):
            text = f"{name} is partly met, but its findings are not both met and not met"
            yield Defect("result", appraisal["id"], text)
        if name in thresholds and (
            disagreement := _threshold_disagreement(selected[name], thresholds[name], result)
        ):
            yield Defect("result", appraisal["id"], f"{name} {disagreement}")
    for point, finding in graph.open_points(appraisal).items():
        if point.kind != "finding":
            continue
        result = results.get(finding["criterion"], {})
        cited = {Unit(appraisal["id"], name) for name in result.get("findings", [])}
        cited |= {unit_of(address) for address in result.get("linked_findings", [])}
        if point.unit not in cited:
            text = f"{finding["criterion"]} does not cite the open finding {point.name}"
            yield Defect("result", appraisal["id"], text)
        elif result.get("criterion_status") == "met" and "reason" not in result:
            text = f"{finding["criterion"]} is met against {point.name} without a reason"
            yield Defect("result", appraisal["id"], text)


def _threshold_disagreement(criterion: Record, threshold: str, result: Record) -> str | None:
    """Return how a status met or not met contradicts the grade of a result, or None.

    The threshold of the mandate is the lowest grade that satisfies the criterion, on a scale that
    lists the grades from the lowest to the highest.
    """
    ranks = {step["grade"]: rank for rank, step in enumerate(criterion.get("scale", []))}
    grade, status = result.get("grade"), result.get("criterion_status")
    if grade not in ranks or threshold not in ranks:
        return None
    if status == "met" and ranks[grade] < ranks[threshold]:
        return f"is met, but its grade {grade} is below the threshold {threshold}"
    if status == "not-met" and ranks[grade] >= ranks[threshold]:
        return f"is not met, but its grade {grade} reaches the threshold {threshold}"
    return None


# --- Notes ----------------------------------------------------------------------------------------


def notes(graph: RecordGraph) -> Defects:
    """Yield the open findings that affect only claims absent from the version evaluated.

    When a synopsis states the version, also yield each affected passage that no part of the
    synopsis cites, since no record shows that the passage states a claim.
    """
    for appraisal in graph.of("appraisal"):
        if "part_of" in appraisal:
            continue
        stated = graph.statement(graph.get(appraisal["source"]), "synopsis")
        for point, content in graph.open_points(appraisal).items():
            parts = affected_parts(graph, content)
            if parts and not any(unit.name in stated for unit in parts):
                text = f"{point.name} affects only claims dropped by this version"
                yield Defect("affected", appraisal["id"], text)
            if stated:
                yield from _uncited_passages(appraisal, point.name, content, stated)


def _uncited_passages(
    appraisal: Record, name: str, finding: Record, stated: dict[str, StatedPart]
) -> Defects:
    """Yield each passage that a finding affects alone and that no part of the synopsis cites."""
    cited = {part.content["passage"] for part in stated.values() if "passage" in part.content}
    for target in affected(finding) or []:
        if "passage" in target and "element" not in target and target["passage"] not in cited:
            text = f"{name} affects the passage {target['passage']}, which no part of the synopsis cites"
            yield Defect("affected", appraisal["id"], text)
