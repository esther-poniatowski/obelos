"""Relations that several records define together: versions, divided files and open points.

The functions read records that satisfy their schemas, whose addresses resolve, and whose chains of
versions end.
"""

from collections.abc import Iterable, Iterator
from typing import NamedTuple

from anagraphe_read import Target

from .records import Record, contract_of

OPEN_STATUSES = ("not-met", "undecided")
STATEMENTS = {
    "synopsis": ("contributions", "main_claims"),
    "approach": ("models", "protocols", "fitting", "data", "methods"),
    "nomenclature": ("terms", "symbols"),
}
POINT_LISTS = {"finding": "findings", "question": "questions", "concern": "concerns"}


class Unit(NamedTuple):
    """Address of a unit: the record and the identifier of the unit in this record."""

    record: str
    name: str


class Point(NamedTuple):
    """Address of a finding, a question or a concern."""

    kind: str
    record: str
    name: str

    @property
    def unit(self) -> Unit:
        """Return the address without the kind."""
        return Unit(self.record, self.name)


class StatedPart(NamedTuple):
    """Named part of a work, with the identifier of the record that states it."""

    record: str
    content: Record


def unit_of(address: Record) -> Unit:
    """Return the address of a unit."""
    return Unit(address["id"], address["unit"])


def is_open(finding: Record) -> bool:
    """Return whether a finding leaves its criterion unsatisfied or undecided."""
    return finding["criterion_status"] in OPEN_STATUSES


class RecordGraph:
    """Records indexed by identifier, with the relations that several records define together."""

    def __init__(self, records: Iterable[Record]) -> None:
        self.records: dict[str, Record] = {}
        for record in records:
            if record["id"] in self.records:
                raise ValueError(f"two records have the identifier {record["id"]}")
            self.records[record["id"]] = record

    def of(self, kind: str) -> list[Record]:
        """Return the records of one type of Obelos."""
        return [
            r for r in self.records.values() if contract_of(r).split("@")[0] == f"obelos:{kind}"
        ]

    def get(self, address: Record) -> Record:
        """Return the record that an address names."""
        return self.records[address["id"]]

    def round_arguments(self, appraisal: Record) -> set[str]:
        """Return the arguments selected by the round of the main appraisal."""
        main = self.main_file(appraisal)
        return {
            section["argument"]["id"]
            for round_ in self.of("round")
            if round_["appraisal"]["id"] == main["id"]
            for document in round_.get("documents", [])
            for section in document["sections"]
            if "argument" in section
        }

    def rejection_graphs(self, appraisal: Record, rejected: Record) -> Iterator[Record]:
        """Find the selected graphs that use the exact premise or contain the reasoning."""
        address = Target.parse(rejected)
        for key in sorted(self.round_arguments(appraisal)):
            graph = self.records.get(key)
            if graph is None or contract_of(graph) != "logismos:argument-graph@3":
                continue
            if address.id == key and any(
                Target(id=key, unit=row["id"]) == address for row in graph["reasonings"]
            ):
                yield graph
            elif Target.parse(graph["claim_set"]) == Target(id=address.id) and any(
                Target.parse(entry["premise"]) == address
                for row in graph["reasonings"]
                for entry in row["premises"]
            ):
                yield graph

    def supporting_reasonings(
        self, claim: Record, appraisal: Record, *, require_round: bool = False
    ) -> Iterator[tuple[Record, Record]]:
        """Yield each graph and reasoning that supports the exact claim of this appraisal.

        A round's reconstruction selects the graphs for that round. A standalone appraisal
        can use the graphs that cite the claim set among the records read. Set
        require_round when the caller needs an explicit selection by the round.
        """
        arguments = self.round_arguments(appraisal)
        address = Target.parse(claim)
        if require_round and not arguments:
            return
        for graph in self.records.values():
            if contract_of(graph) != "logismos:argument-graph@3":
                continue
            if arguments and graph["id"] not in arguments:
                continue
            if Target.parse(graph["claim_set"]) != Target(id=address.id):
                continue
            for reasoning in graph["reasonings"]:
                if (
                    reasoning["relation"] == "supports"
                    and Target.parse(reasoning["conclusion"]) == address
                ):
                    yield graph, reasoning

    # --- Versions ---

    def _lineage(self, record: Record) -> Iterator[Record]:
        """Yield a record and its successive predecessors, until the first or a repeated one."""
        seen: set[str] = set()
        while record["id"] not in seen:
            yield record
            seen.add(record["id"])
            if "previous" not in record:
                return
            record = self.get(record["previous"])

    def versions(self, source: Record) -> list[str]:
        """Return the identifiers of a source and of its earlier versions, the latest first."""
        return [version["id"] for version in self._lineage(source)]

    def ancestors(self, appraisal: Record) -> list[str]:
        """Return the identifiers of the appraisals that precede an appraisal."""
        return [earlier["id"] for earlier in self._lineage(appraisal)][1:]

    def statement(self, source: Record, kind: str) -> dict[str, StatedPart]:
        """Return the named parts of a version, joined from the records of its earlier versions.

        Parameters
        ----------
        source : Record
            Version of the work.
        kind : str
            Type of the records joined, as a key of `STATEMENTS`.

        Returns
        -------
        dict of str to StatedPart
            The parts that the version holds, by identifier.
        """
        parts: dict[str, StatedPart] = {}
        for version in reversed(self.versions(source)):
            for record in self.of(kind):
                if record["source"]["id"] != version:
                    continue
                for name in record.get("dropped", []):
                    parts.pop(name, None)
                for section in STATEMENTS[kind]:
                    for part in record.get(section, []):
                        parts[part["id"]] = StatedPart(record["id"], part)
        return parts

    # --- Divided appraisals ---

    def main_file(self, appraisal: Record) -> Record:
        """Return the main file of an appraisal."""
        return self.get(appraisal["part_of"]) if "part_of" in appraisal else appraisal

    def files(self, appraisal: Record) -> list[Record]:
        """Return the main file of an appraisal and its part files."""
        parts = [
            a for a in self.of("appraisal") if a.get("part_of", {}).get("id") == appraisal["id"]
        ]
        return [appraisal, *parts]

    # --- Open points ---

    def kind(self, address: Record) -> str | None:
        """Return the type of the unit that an address names, as its appraisal declares it.

        The value is None when no appraisal read declares the unit.
        """
        record = self.records.get(address["id"], {})
        for kind, section in POINT_LISTS.items():
            if any(item["id"] == address["unit"] for item in record.get(section, [])):
                return kind
        return None

    def point(self, entry: Record) -> Point | None:
        """Return the point that an entry names, or None for a comment by another evaluator."""
        if "point" not in entry:
            return None
        address = entry["point"]
        kind = self.kind(address)
        if kind is None:
            raise ValueError(f"no appraisal declares the unit {address["unit"]}")
        return Point(kind, *unit_of(address))

    def new_points(self, appraisal: Record) -> dict[Point, Record]:
        """Return the open points that an appraisal raises.

        A question cited by an open finding is settled with this finding, so it is not a separate
        point.
        """
        points: dict[Point, Record] = {}
        for file in self.files(appraisal):
            findings = [finding for finding in file.get("findings", []) if is_open(finding)]
            cited = {name for finding in findings for name in finding.get("questions", [])}
            for finding in findings:
                points[Point("finding", file["id"], finding["id"])] = finding
            for question in file.get("questions", []):
                if question["status"] == "open" and question["id"] not in cited:
                    points[Point("question", file["id"], question["id"])] = question
            for concern in file.get("concerns", []):
                if concern["status"] == "open":
                    points[Point("concern", file["id"], concern["id"])] = concern
        return points

    def follow_up(self, appraisal: Record) -> dict[Point, Record]:
        """Return the follow-up entries of an appraisal on points of Obelos records."""
        entries = {}
        for file in self.files(appraisal):
            for entry in file.get("follow_up", []):
                point = self.point(entry)
                if point is not None:
                    entries[point] = entry
        return entries

    def open_points(self, appraisal: Record) -> dict[Point, Record]:
        """Return every point that remains open after an appraisal, whatever version raised it.

        An earlier point remains open when its entry says so without a new finding, or when it has
        no entry.
        """
        if "previous" not in appraisal:
            return self.new_points(appraisal)
        entries = self.follow_up(appraisal)
        kept = {}
        for point, content in self.open_points(self.get(appraisal["previous"])).items():
            entry = entries.get(point)
            if entry is None or (entry["status"] == "not-addressed" and "findings" not in entry):
                kept[point] = content
        return {**kept, **self.new_points(appraisal)}
