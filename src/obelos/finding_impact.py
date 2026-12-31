"""Conditional support reports for the reasonings cited by an Obelos finding."""

from pathlib import Path
from collections.abc import Iterator

from anagraphe_read import Target
from logismos import ClaimImpact, premise_reference
from logismos.workspace import load_argument_workspace

from .record_graph import RecordGraph
from .records import Record


def _link(path: str, label: str, value: str, graph: str, reasoning: str) -> Record:
    return {
        "kind": "context", "path": path, "label": label, "value": value,
        "target": {"id": graph, "unit": reasoning},
    }


def _report(
    path: str, graph: Record, failed: str, impacts: tuple[ClaimImpact, ...],
) -> Iterator[Record]:
    """Describe each lost or surviving route, then locate the other inputs to joint conclusions."""
    identifier = graph["id"]
    label = f"If {failed} is rejected"
    affected = {impact.claim.unit for impact in impacts if impact.claim and impact.affected}
    by_id = {row["id"]: row for row in graph["reasonings"]}
    other_inputs: set[str] = set()
    for impact in impacts:
        if not impact.affected:
            continue
        for route in impact.lost:
            if not route.target or not route.target.unit:
                continue
            reasoning = by_id[route.target.unit]
            if reasoning.get("use") != "combine":
                continue
            inputs = {
                premise["unit"] for entry in reasoning["premises"]
                if isinstance(premise := premise_reference(entry), dict)
                and premise["id"] == graph["claim_set"]["id"]
            }
            if inputs & affected:
                other_inputs.update(inputs - affected)

    selected = [impact for impact in impacts if impact.affected]
    selected.extend(
        impact for impact in impacts if impact.claim and impact.claim.unit in other_inputs
    )
    for impact in selected:
        claim = impact.claim.unit if impact.claim else f"Claim {impact.claim_index + 1}"
        for state, routes in (
            ("Blocked", impact.lost), ("Still available", impact.available),
            ("Unresolved", impact.unresolved),
        ):
            for route in routes:
                if not route.target or not route.target.unit:
                    continue
                if not impact.affected and route.relation != "supports":
                    continue
                reasoning = route.target.unit
                text = f"{state} · {claim} · {reasoning}"
                if route.applies_when:
                    text += f" · {route.applies_when}"
                yield _link(path, label, text, identifier, reasoning)


def impact_context(
    records: RecordGraph, appraisal: Record, file: str, configuration: str, finding_id: str,
) -> list[Record]:
    """Simulate each direct support separately for one adverse finding in the current round."""
    contexts: list[Record] = []
    for index, finding in enumerate(appraisal.get("findings", [])):
        if finding.get("id") != finding_id or finding.get("criterion_status") != "not-met":
            continue
        target = finding.get("target", {})
        for position, row in enumerate(target.get("claims", [])):
            claim = row.get("claim")
            if not isinstance(claim, dict) or not claim.get("id") or not claim.get("unit"):
                continue
            path = f"findings[{index}].target.claims[{position}].claim"
            for graph, reasoning in records.supporting_reasonings(claim, appraisal, require_round=True):
                try:
                    root = next(
                        (p for p in Path(file).resolve().parents if (p / configuration).is_file()),
                        None,
                    )
                    if root is None:
                        raise ValueError(f"Cannot locate {configuration}.")
                    workspace = load_argument_workspace(
                        root, Target(id=graph["id"]), config=root / configuration,
                    )
                    failed = Target(id=graph["id"], unit=reasoning["id"])
                    impacts = workspace.support_impact(failed, include_unchanged=True)
                    contexts.extend(_report(path, graph, reasoning["id"], impacts))
                except (ValueError, OSError, KeyError) as error:
                    contexts.append({"path": path, "severity": "error", "message": str(error)})
    return contexts
