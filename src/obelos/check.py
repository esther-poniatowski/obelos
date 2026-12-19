"""Application of every rule to a set of records, in ordered stages.

A stage reads through the content that the preceding stages have checked, so the first stage that
finds a defect is the last one applied.
"""

from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from typing import NamedTuple

from . import schemas, shared_rules
from .peer_review import rules as peer_review_rules
from .record_graph import RecordGraph
from .records import Defect, Record, contract_of

RULES = {
    "file": "A file is readable, and each of its records has an identifier.",
    "schema": "A record satisfies the schema of its type.",
    "unique": "An identifier or a key names one item.",
    **shared_rules.RULES,
    **peer_review_rules.RULES,
    "main-file": "A round, a later appraisal and a part file name the main file of an appraisal.",
}


class Stage(NamedTuple):
    """Rules applied together, with the description of what they check."""

    label: str
    sources: tuple[Callable[[RecordGraph], Iterable[Defect]], ...]


@dataclass(frozen=True)
class Examination:
    """Result of the rules on a set of records.

    Attributes
    ----------
    defects : list of Defect
        The defects found by the last stage applied.
    notes : list of Defect
        The points that deserve a second reading, although no rule is violated.
    skipped : list of str
        The descriptions of the stages that have not been applied.
    graph : RecordGraph or None
        The records, when their links can be followed.
    """

    defects: list[Defect]
    notes: list[Defect] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    graph: RecordGraph | None = None


def _schema_defects(graph: RecordGraph) -> Iterator[Defect]:
    """Yield the defects of each record alone, and the types that Obelos does not define."""
    for record in graph.records.values():
        contract = contract_of(record)
        if contract in schemas.contracts():
            for rule, text in schemas.errors(contract, record):
                yield Defect(rule, record["id"], text)
        elif contract.startswith("obelos:"):
            yield Defect("schema", record["id"], f"Obelos defines no record type {contract}")


STAGES = (
    Stage("the form of each record", (_schema_defects,)),
    Stage(
        "the addresses",
        (
            shared_rules.address_defects,
            shared_rules.linked_finding_defects,
            peer_review_rules.address_defects,
        ),
    ),
    Stage(
        "the history of the records",
        (shared_rules.history_defects, peer_review_rules.history_defects),
    ),
    Stage(
        "the relations between the records",
        (shared_rules.relation_defects, peer_review_rules.relation_defects),
    ),
)


def check(records: Iterable[Record], unread: Iterable[Defect] = ()) -> Examination:
    """Return the defects of the first stage that finds any.

    Parameters
    ----------
    records : iterable of Record
        The records, each with an identifier.
    unread : iterable of Defect
        The defects of the files that hold the records. They belong to the first stage.

    Returns
    -------
    Examination
        The defects, the notes and the stages skipped.
    """
    records = list(records)
    labels = [stage.label for stage in STAGES]
    found = set(unread)
    for identifier in shared_rules.repeated(record["id"] for record in records):
        found.add(Defect("unique", identifier, "several records have this identifier"))
    graph = RecordGraph({record["id"]: record for record in records}.values())
    for rank, stage in enumerate(STAGES, start=1):
        found.update(defect for source in stage.sources for defect in source(graph))
        if found:
            followed = graph if rank == len(STAGES) else None
            return Examination(sorted(found), skipped=labels[rank:], graph=followed)
    notes = {*shared_rules.notes(graph), *peer_review_rules.notes(graph)}
    return Examination([], notes=sorted(notes), graph=graph)
