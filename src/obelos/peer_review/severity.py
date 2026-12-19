"""Severity of the open findings of a round, as the entries of the evaluator fix it."""

from ..record_graph import RecordGraph, Unit, unit_of
from ..records import Record

# The order ranks the classes from the heaviest defect to the absence of class.
SEVERITIES = ("decisive", "major", "minor", "none")


def severities(graph: RecordGraph, round_: Record) -> dict[Unit, str]:
    """Return the severity of each open finding of a round.

    The value is `none` when neither a change nor an argument against any change concerns the
    finding.
    """
    roles: dict[Unit, set[str]] = {}
    for change in round_.get("changes", []):
        for address in change.get("findings", []):
            roles.setdefault(unit_of(address), set()).add(change["role"])
    decisive = {unit_of(entry["finding"]) for entry in round_.get("without_remedy", [])}
    found = {}
    for point in graph.open_points(graph.get(round_["appraisal"])):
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
        found[point.unit] = severity
    return found
