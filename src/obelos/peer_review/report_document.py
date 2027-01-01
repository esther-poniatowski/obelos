"""Resolved documents of the report of a round.

A resolved document holds every value that Obelos derives for one document of a round: the
findings that each section selects, in their order and their groups, the severity and the printed
reference of each open finding, and the labels of each passage. A template typesets the document
from this record alone, under the contract `obelos:report-document@1`.

The printed reference of a comment follows the pattern of its severity, in which `{n}` stands for
the rank of the comment among the comments of that severity in the document. A comment is an open
finding, or a group of findings with a basis in a section whose `numbering` is `groups`; the
severity of such a group is the highest among its open findings. Obelos ships one pattern per
severity, and a document of the round overrides each of them under `reference_patterns`.
"""

import json
from collections.abc import Iterable
from importlib.resources import files
from typing import Any, NamedTuple

import yaml

from ..citations import CITATION, cited_finding, cited_work, citations, substitute, work_citations
from ..record_graph import RecordGraph, Unit, unit_of
from ..records import Defect, Record, affected
from ..shared_rules import mandate_criteria
from .selection import questions_to_the_authors, readers, selected, uploaded
from .severity import SEVERITIES, severities

CONTRACT = "obelos:report-document@1"
PATTERNS = "data/report-document/reference-patterns.yml"

# The defects that stop the command: a document would show a point that the round omits, or would
# hide from the authors a point that they must read.
STOP_RULES = ("contradiction", "hidden")


class UnresolvedValue(Exception):
    """A value that a resolved document requires and that the records do not give."""


def unnamed_passages(document: Record) -> list[str]:
    """Return the identifier of each passage of a resolved document without a label or a title.

    A template prints such a passage by its identifier in words. An identifier keeps no capitals
    and no hyphen of a compound word, so the printed words may differ from those of the passage.

    Parameters
    ----------
    document : Record
        A resolved document, as `report_documents` returns it.

    Returns
    -------
    list of str
        The identifiers, each once, in the order of their first appearance.
    """
    found: dict[str, None] = {}

    def visit(node: object) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ("passage", "container") and isinstance(value, dict):
                    if "source_label" not in value and "title" not in value:
                        found[value["id"]] = None
                visit(value)
        elif isinstance(node, list):
            for item in node:
                visit(item)

    visit(document)
    return list(found)


class _Reference(NamedTuple):
    """Printed reference of a comment, with the severity and the rank that give it."""

    text: str
    severity: str
    rank: int


def shipped_patterns() -> dict[str, str]:
    """Return the reference patterns that Obelos ships, by severity."""
    text = (files("obelos") / PATTERNS).read_text(encoding="utf-8")
    return dict(yaml.safe_load(text))


def stopping_defects(defects: Iterable[Defect], round_: Record) -> list[Defect]:
    """Return the defects of a round that forbid writing its documents."""
    return [d for d in defects if d.rule in STOP_RULES and d.record == round_["id"]]


def report_documents(
    graph: RecordGraph, round_: Record, defects: Iterable[Defect], patterns: dict[str, str]
) -> list[Record]:
    """Return the resolved record of each document that an answer of a round uploads.

    Parameters
    ----------
    graph : RecordGraph
        The records read, every rule checked.
    round_ : Record
        The round whose documents are resolved.
    defects : iterable of Defect
        The violations found in the records read, which each document lists.
    patterns : dict of str to str
        The reference pattern of each severity, before the overrides of a document.

    Raises
    ------
    UnresolvedValue
        When a passage or a criterion cited by a selected point is not declared.
    """
    listed = [{"code": d.rule, "message": f"{d.record}: {d.text}"} for d in defects]
    resolver = _Resolver(graph, round_)
    holders: dict[str, list[str]] = {}
    documents: dict[str, Record] = {}
    for answer, document in uploaded(round_):
        holders.setdefault(document["id"], []).extend(readers(graph, round_, answer))
        documents[document["id"]] = document
    return [
        {
            "_schema": CONTRACT,
            "round": {"id": round_["id"]},
            "document": name,
            "title": document["title"],
            "readers": list(dict.fromkeys(holders[name])),
            "defects": listed,
            "sections": _DocumentBuilder(
                resolver, document, {**patterns, **document.get("reference_patterns", {})}
            ).cited(),
        }
        for name, document in documents.items()
    ]


class _Resolver:
    """Values of the records that a resolved document copies: findings, passages and changes."""

    def __init__(self, graph: RecordGraph, round_: Record) -> None:
        self.graph = graph
        self.round = round_
        self.appraisal = graph.get(round_["appraisal"])
        self.severities = severities(graph, round_)
        self.no_change = {
            unit_of(entry["finding"]): entry["argument"]
            for entry in round_.get("critical_flaws", [])
        }

    # --- Points ---

    def finding(self, unit: Unit, reference: str | None) -> Record:
        """Return the resolved finding that a unit names, with its printed reference.

        The reference is None for a finding met, and for a finding of a numbered group.
        """
        file = self.graph.records[unit.record]
        content = self.finding_content(unit)
        source = self.source_of(file)
        resolved: Record = {
            "point": {"id": unit.record, "unit": unit.name},
            "title": content["title"],
        }
        if content["criterion_status"] != "met":
            if reference is not None:
                resolved["reference"] = reference
            resolved["severity"] = self.severities[unit]
            if unit in self.no_change:
                resolved["no_change_reason"] = self.no_change[unit]
        resolved["criterion"] = self._criterion(file, content["criterion"])
        resolved["criterion_status"] = content["criterion_status"]
        resolved["target"] = self.target(source, content["target"])
        resolved["reasons"] = [self._reason(source, reason) for reason in content["reasons"]]
        if "weighing" in content:
            resolved["weighing"] = content["weighing"]
        if "consequence" in content:
            consequence = {}
            if "statement" in content["consequence"]:
                consequence["statement"] = content["consequence"]["statement"]
            targets = affected(content) or []
            if targets:
                consequence["affected"] = [self.target(source, t) for t in targets]
            if consequence:
                resolved["consequence"] = consequence
        resolved["changes"] = [
            self.change(change)
            for change in self.round.get("changes", [])
            if unit in {unit_of(a) for a in change.get("findings", [])}
        ]
        return resolved

    def question(self, unit: Unit) -> Record:
        """Return the resolved question that a unit names."""
        file = self.graph.records[unit.record]
        content = next(q for q in file.get("questions", []) if q["id"] == unit.name)
        return {
            "point": {"id": unit.record, "unit": unit.name},
            "title": content["title"],
            "target": self.target(self.source_of(file), content["target"]),
            "question": content["question"],
        }

    def finding_content(self, unit: Unit) -> Record:
        """Return the finding that a unit names, as its appraisal file states it."""
        file = self.graph.records[unit.record]
        return next(f for f in file.get("findings", []) if f["id"] == unit.name)

    def is_open(self, unit: Unit) -> bool:
        """Return whether a finding is open, so that it receives a severity and a reference."""
        return unit in self.severities

    # --- Parts of the source ---

    def target(self, source: Record, target: Record) -> Record:
        """Return a target, each passage given with its labels and each unit with its address."""
        if target.get("whole_work"):
            return {"whole_work": True}
        resolved: Record = {}
        if "passage" in target:
            resolved["passage"] = self.passage(source, target["passage"])
        if "claims" in target:
            resolved["claims"] = [self.unit(row["claim"]) for row in target["claims"]]
        for key in ("element", "premise"):
            if key in target:
                resolved[key] = self.unit(target[key])
        return resolved

    def unit(self, address: Record) -> Record:
        """Return a unit of another record with its address, and its statement when read."""
        resolved: Record = {"address": dict(address)}
        declared = _declaration(self.graph, address)
        if declared is not None and isinstance(declared[1].get("statement"), str):
            resolved["statement"] = declared[1]["statement"]
        return resolved

    def passage(self, source: Record, name: str, seen: frozenset[str] = frozenset()) -> Record:
        """Return a passage of a source with its type, its labels and its enclosing passage."""
        declared = {passage["id"]: passage for passage in source.get("passages", [])}
        if name not in declared or name in seen:
            raise UnresolvedValue(f"the source {source["id"]} declares no passage {name}")
        passage = declared[name]
        resolved: Record = {"id": name, "type": passage["type"]}
        if "title" in passage:
            resolved["title"] = passage["title"]
        if "source_label" in passage:
            resolved["source_label"] = passage["source_label"]
        if "container" in passage:
            resolved["container"] = self.passage(source, passage["container"], seen | {name})
        return resolved

    def change(self, change: Record) -> Record:
        """Return a change of the round, its target given with its labels."""
        resolved: Record = {"id": change["id"]}
        stated = self._stated_change(change)
        if "title" in change or "title" in stated:
            resolved["title"] = change.get("title", stated.get("title"))
        resolved["change"] = stated["change"]
        if "role" in change:
            resolved["role"] = change["role"]
        if "target" in change:
            resolved["target"] = self.target(self.source_of(self.appraisal), change["target"])
        for key in ("benefit", "references"):
            if key in change:
                resolved[key] = change[key]
        return resolved

    def _stated_change(self, change: Record, seen: frozenset[str] = frozenset()) -> Record:
        """Return the change that states the text of a change, following each `repeats`."""
        if "repeats" not in change:
            return change
        address = change["repeats"]
        key = f"{address['id']}#{address['unit']}"
        earlier = next(
            (c for c in self.graph.records.get(address["id"], {}).get("changes", [])
             if c["id"] == address["unit"]),
            None,
        )
        if earlier is None or key in seen:
            raise UnresolvedValue(f"the change {change['id']} repeats no stated change {key}")
        return self._stated_change(earlier, seen | {key})

    def _reason(self, source: Record, reason: Record) -> Record:
        """Return a reason with each passage of its evidence given with its labels.

        A work that the statement or the reasoning cites inline is marked as such.
        """
        text = reason["statement"] + "\n" + reason.get("reasoning", "")
        inline = {name for record, name in work_citations(text) if not record}
        evidence: list[Record] = []
        for item in reason["evidence"]:
            if "passage" in item:
                evidence.append({"passage": self.passage(source, item["passage"])})
            elif "work" in item and item["work"].get("id") in inline:
                evidence.append({"work": item["work"], "cited_inline": True})
            else:
                evidence.append(item)
        resolved: Record = {
            "stance": reason["stance"],
            "statement": reason["statement"],
            "evidence": evidence,
        }
        if "reasoning" in reason:
            resolved["reasoning"] = reason["reasoning"]
        if "argument" in reason:
            resolved["argument"] = self.unit(reason["argument"])
        return resolved

    def _criterion(self, file: Record, name: str) -> Record:
        """Return the identifier and the condition of a criterion of the mandate of a file."""
        mandate = self.graph.get(self.graph.main_file(file)["mandate"])
        criterion = mandate_criteria(self.graph, mandate).get(name)
        if criterion is None:
            raise UnresolvedValue(f"the mandate {mandate["id"]} selects no criterion {name}")
        return {"id": name, "condition": criterion["condition"]}

    def source_of(self, file: Record) -> Record:
        """Return the source that an appraisal file evaluates."""
        return self.graph.get(self.graph.main_file(file)["source"])


class _DocumentBuilder:
    """Sections of one document, with the printed reference of each comment presented.

    `references` maps each open finding presented to the reference that cites it, its own or that
    of its numbered group. `group_references` maps each numbered group, by its section and its
    rank, to its reference.
    """

    def __init__(self, resolver: _Resolver, document: Record, patterns: dict[str, str]) -> None:
        self.resolver = resolver
        self.document = document
        self.groups = {
            section["id"]: self._groups(section)
            for section in document["sections"]
            if section["content"] == "findings"
        }
        self.numbered = {
            section["id"]
            for section in document["sections"]
            if section["content"] == "findings" and section.get("numbering") == "groups"
        }
        self.references: dict[Unit, _Reference] = {}
        self.group_references: dict[tuple[str, int], _Reference] = {}
        self._number(patterns)

    def sections(self) -> list[Record]:
        """Return the resolved sections, in the order of the document."""
        return [self._section(section) for section in self.document["sections"]]

    def cited(self) -> list[Record]:
        """Return the resolved sections, each inline citation replaced by its reference.

        Raises
        ------
        UnresolvedValue
            When a citation names no finding, or a finding that the document presents under no
            reference.
        """
        return _replace(
            self.sections(), lambda text: substitute(text, self._citation, self._work_citation)
        )

    def _text_of(self, unit: Unit) -> str | None:
        """Return the printed reference of a finding, None when the document gives it none."""
        reference = self.references.get(unit)
        return None if reference is None else reference.text

    def _cited_unit(self, record: str, name: str) -> Unit:
        """Return the finding that a citation names, which the document presents."""
        found = cited_finding(self.resolver.graph, self.resolver.appraisal, record, name)
        if isinstance(found, str):
            raise UnresolvedValue(found)
        if found not in self.references:
            raise UnresolvedValue(
                f"a text cites the finding {found.record}#{found.name}, which the document "
                f"{self.document["id"]} presents under no reference"
            )
        return found

    def _citation(self, record: str, name: str) -> str:
        """Return the printed reference of the comment that presents a cited finding."""
        return self.references[self._cited_unit(record, name)].text

    def _work_citation(self, record: str, name: str) -> str:
        """Return the citation of a cited work, followed by its location when it has one."""
        work = cited_work(self.resolver.graph, self.resolver.appraisal, record, name)
        if isinstance(work, str):
            raise UnresolvedValue(work)
        return work["citation"] + (", " + work["location"] if "location" in work else "")

    def _section(self, section: Record) -> Record:
        """Return one resolved section."""
        resolver = self.resolver
        resolved: Record = {"id": section["id"]}
        if "title" in section:
            resolved["title"] = section["title"]
        resolved["content"] = content = section["content"]
        for key in ("text", "locations"):
            if key in section:
                resolved[key] = section[key]
        round_ = resolver.round
        if content == "overview":
            resolved["entries"] = [self._entry(e) for e in resolver.appraisal.get("overview", [])]
        elif content == "strengths":
            units = selected(resolver.graph, round_, section)
            resolved["findings"] = [resolver.finding(unit, None) for unit in units]
        elif content == "questions":
            points = questions_to_the_authors(resolver.graph, resolver.appraisal)
            resolved["questions"] = [resolver.question(point.unit) for point in points]
        elif content == "findings":
            resolved["groups"] = []
            for rank, (basis, units) in enumerate(self.groups[section["id"]]):
                group: Record = dict(basis)
                numbered = self.group_references.get((section["id"], rank))
                if numbered is not None:
                    group["reference"], group["severity"] = numbered.text, numbered.severity
                group["findings"] = [
                    resolver.finding(unit, None if numbered else self._text_of(unit))
                    for unit in units
                ]
                resolved["groups"].append(group)
        elif content in ("additions", "literature"):
            resolved["changes"] = [
                resolver.change(change)
                for change in round_.get("changes", [])
                if _presented(change, content)
            ]
        elif content == "argument":
            resolved["argument"] = {"id": section["argument"]["id"]}
        return resolved

    def _entry(self, entry: Record) -> Record:
        """Return one resolved entry of the overview, each key finding with its reference."""
        appraisal = self.resolver.appraisal
        units = [Unit(appraisal["id"], name) for name in entry.get("findings", [])]
        units += [unit_of(address) for address in entry.get("linked_findings", [])]
        inline = {
            self.references[self._cited_unit(record, name)].text
            for record, name in citations(entry["statement"])
        }
        findings = []
        for unit in dict.fromkeys(units):
            cited: Record = {"point": {"id": unit.record, "unit": unit.name}}
            if unit in self.references:
                reference = self.references[unit]
                cited.update(
                    reference=reference.text, severity=reference.severity, rank=reference.rank
                )
                if reference.text in inline:
                    cited["cited_inline"] = True
            findings.append(cited)
        resolved: Record = {"id": entry["id"]}
        if "title" in entry:
            resolved["title"] = entry["title"]
        return {
            **resolved,
            "target": self.resolver.target(self.resolver.source_of(appraisal), entry["target"]),
            "statement": entry["statement"],
            "findings": findings,
        }

    def _groups(self, section: Record) -> list[tuple[Record, list[Unit]]]:
        """Return the groups of a section of findings, each with its basis and its findings.

        The findings that a section grouped by themes selects outside every theme form a last
        group without a basis, so that the document presents every finding that it selects.
        """
        resolver = self.resolver
        units = selected(resolver.graph, resolver.round, section)
        grouping = section.get("grouping")
        if grouping == "themes":
            groups = []
            for theme in section["themes"]:
                members = [unit_of(address) for address in theme["findings"]]
                basis = {"theme": theme["title"]}
                for key in ("text", "change_labels"):
                    if key in theme:
                        basis[key] = theme[key]
                groups.append((basis, members))
            grouped = {unit for _, members in groups for unit in members}
            rest = [unit for unit in units if unit not in grouped]
            return groups + ([({}, rest)] if rest else [])
        if grouping == "concern":
            return self._concerns(units)
        return [({}, units)] if units else []

    def _concerns(self, units: list[Unit]) -> list[tuple[Record, list[Unit]]]:
        """Group findings by the first claim that each affects, else by the kind of its target.

        A finding that affects no claim and targets the whole work joins a last group without a
        basis.
        """
        resolver = self.resolver
        groups: dict[str, tuple[Record, list[Unit]]] = {}
        for unit in units:
            file = resolver.graph.records[unit.record]
            content = resolver.finding_content(unit)
            source = resolver.source_of(file)
            targets = affected(content) or []
            basis: Record
            if targets:
                basis = {"claim": resolver.target(source, targets[0])}
            elif kind := _part_kind(resolver, source, content["target"]):
                basis = {"part_kind": kind}
            else:
                basis = {}
            key = json.dumps(basis, sort_keys=True)
            groups.setdefault(key, (basis, []))[1].append(unit)
        unbased = groups.pop(json.dumps({}), None)
        return [*groups.values(), *([unbased] if unbased else [])]

    def _number(self, patterns: dict[str, str]) -> None:
        """Give each comment its printed reference, in the order of first appearance.

        A numbered group takes one reference, and its open findings are cited by it. A finding
        presented twice keeps the reference of its first appearance.
        """
        ranks: dict[str, int] = {}

        def reference(severity: str) -> _Reference:
            ranks[severity] = ranks.get(severity, 0) + 1
            rank = ranks[severity]
            return _Reference(patterns[severity].replace("{n}", str(rank)), severity, rank)

        severities = self.resolver.severities
        for section, groups in self.groups.items():
            for rank, (basis, units) in enumerate(groups):
                open_units = [unit for unit in units if self.resolver.is_open(unit)]
                if section in self.numbered and basis and open_units:
                    severity = min((severities[u] for u in open_units), key=SEVERITIES.index)
                    printed = reference(severity)
                    self.group_references[(section, rank)] = printed
                    for unit in open_units:
                        self.references.setdefault(unit, printed)
                    continue
                for unit in open_units:
                    if unit not in self.references:
                        self.references[unit] = reference(severities[unit])


def _replace(node: Any, change: Any) -> Any:
    """Return a copy of a resolved value with each string that holds a citation changed."""
    if isinstance(node, str):
        return change(node) if CITATION.search(node) else node
    if isinstance(node, dict):
        return {key: _replace(value, change) for key, value in node.items()}
    if isinstance(node, list):
        return [_replace(value, change) for value in node]
    return node


def _presented(change: Record, content: str) -> bool:
    """Return whether a section of additions or of literature presents a change."""
    if content == "literature":
        return "references" in change
    return "benefit" in change and "references" not in change


def _part_kind(resolver: _Resolver, source: Record, target: Record) -> str | None:
    """Return the kind of part that a target names: the type of its passage, else the list of its
    element in the record that declares it, such as terms. None for the whole work."""
    if "passage" in target:
        return str(resolver.passage(source, target["passage"])["type"])
    if "claims" in target:
        return "claims"
    if "element" in target:
        declared = _declaration(resolver.graph, target["element"])
        if declared is not None:
            return declared[0]
    return None


def _declaration(graph: RecordGraph, address: Record) -> tuple[str, Record] | None:
    """Return the list of a record that declares the unit of an address, and the unit.

    None when no record read declares the unit, or when the address names a whole record.
    """
    record = graph.records.get(address["id"], {})
    for key, value in record.items():
        if not isinstance(value, list):
            continue
        for item in value:
            if isinstance(item, dict) and item.get("id") == address.get("unit"):
                return key, item
    return None


class _BlockDumper(yaml.SafeDumper):  # pylint: disable=too-many-ancestors  # bases of PyYAML
    """Dumper that writes a text of several lines as a literal block."""


def _text(dumper: yaml.SafeDumper, value: str) -> Any:
    style = "|" if "\n" in value else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


_BlockDumper.add_representer(str, _text)


def dump(document: Record) -> str:
    """Return the YAML text of a resolved document, in the order of its fields."""
    return yaml.dump(document, Dumper=_BlockDumper, sort_keys=False, allow_unicode=True, width=100)
