"""Resolution of the links between records: versions, divided files, open points and severities.

The functions read records that already satisfy their schemas and whose addresses resolve.
"""

from collections.abc import Iterable, Iterator
from typing import Any, NamedTuple

Record = dict[str, Any]

OPEN_STATUSES = ("not-met", "undecided")
POINT_KINDS = ("finding", "question", "concern")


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
    """Part of a work stated by a synopsis, with the synopsis that states it."""

    section: str
    synopsis: str


def unit_of(address: Record) -> Unit:
    """Return the address of a unit."""
    return Unit(address["id"], address["unit"])


def point_of(entry: Record) -> Point | None:
    """Return the point that an entry names, or None for a comment by another evaluator."""
    for kind in POINT_KINDS:
        if kind in entry:
            return Point(kind, *unit_of(entry[kind]))
    return None


def is_open(finding: Record) -> bool:
    """Return whether a finding leaves its criterion unsatisfied or undecided."""
    return finding["criterion_status"] in OPEN_STATUSES


class RecordGraph:
    """Records indexed by identifier, with the relations that several records define together."""

    def __init__(self, records: Iterable[Record]) -> None:
        self.records: dict[str, Record] = {}
        for record in records:
            if record["id"] in self.records:
                raise ValueError(f"two records have the identifier {record['id']}")
            self.records[record["id"]] = record

    def of(self, kind: str) -> list[Record]:
        """Return the records of one type of Obelos."""
        return [r for r in self.records.values() if r["_schema"] == f"obelos:{kind}@1"]

    def get(self, address: Record) -> Record:
        """Return the record that an address names."""
        return self.records[address["id"]]

    # --- Versions ---

    def _lineage(self, record: Record) -> Iterator[Record]:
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

    def statement(self, source: Record) -> dict[str, StatedPart]:
        """Return the named parts of a work, joined from the synopses of its successive versions."""
        parts: dict[str, StatedPart] = {}
        for version in reversed(self.versions(source)):
            for synopsis in self.of("synopsis"):
                if synopsis["source"]["id"] != version:
                    continue
                for name in synopsis.get("dropped", []):
                    parts.pop(name, None)
                for section in ("approach", "contributions", "main_claims"):
                    for part in synopsis.get(section, []):
                        parts[part["id"]] = StatedPart(section, synopsis["id"])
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
                point = point_of(entry)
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
            if entry is None or (entry["status"] == "unresolved" and "findings" not in entry):
                kept[point] = content
        return {**kept, **self.new_points(appraisal)}

    # --- Severity ---

    def severities(self, round_: Record) -> dict[Unit, str]:
        """Return the severity of each open finding of a round, as the evaluator's entries give it.

        The value is `none` when neither a change nor an argument against any change concerns the
        finding.
        """
        roles: dict[Unit, set[str]] = {}
        for change in round_.get("changes", []):
            for address in change.get("findings", []):
                roles.setdefault(unit_of(address), set()).add(change["role"])
        decisive = {unit_of(entry["finding"]) for entry in round_.get("without_remedy", [])}
        severities = {}
        for point in self.open_points(self.get(round_["appraisal"])):
            if point.kind != "finding":
                continue
            if point.unit in decisive:
                severity = "decisive"
            elif "condition" in roles.get(point.unit, set()):
                severity = "major"
            elif point.unit in roles:
                severity = "minor"
            else:
                severity = "none"
            severities[point.unit] = severity
        return severities
