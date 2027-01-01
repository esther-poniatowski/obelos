"""Conditional support reports for a premise or reasoning rejected in a finding."""

from pathlib import Path
from collections.abc import Iterator

from anagraphe_read import Target
from logismos import ClaimImpact, premise_reference
from logismos.workspace import ArgumentWorkspace, load_argument_workspace

from .record_graph import RecordGraph
from .records import Record


def _link(path: str, label: str, value: str, graph: str, reasoning: str) -> Record:
    return {
        "kind": "context",
        "path": path,
        "label": label,
        "value": value,
        "target": {"id": graph, "unit": reasoning},
    }


def _report(
    path: str,
    graph: Record,
    failed: Target,
    impacts: tuple[ClaimImpact, ...],
) -> Iterator[Record]:
    """Describe each lost or surviving route, then locate the other inputs to joint conclusions."""
    identifier = graph["id"]
    label = f"If {failed.unit} is rejected"
    affected = {impact.claim.unit for impact in impacts if impact.claim and impact.affected}
    by_id = {row["id"]: row for row in graph["reasonings"]}
    inputs_by_reasoning = {
        row["id"]: {
            premise["unit"]
            for entry in row["premises"]
            if isinstance(premise := premise_reference(entry), dict)
            and premise["id"] == graph["claim_set"]["id"]
        }
        for row in graph["reasonings"]
    }
    other_inputs: set[str] = set()
    for impact in impacts:
        if not impact.affected:
            continue
        for route in impact.lost:
            if not route.target or not route.target.unit:
                continue
            reasoning = by_id[route.target.unit]
            if reasoning.get("use") != "combine" and failed.id != graph["claim_set"]["id"]:
                continue
            inputs = inputs_by_reasoning[reasoning["id"]]
            if inputs & affected or failed.unit in inputs:
                other_inputs.update(inputs - affected - {failed.unit})

    # A surviving input may also support a separate combination that remains available.
    for impact in impacts:
        if impact.affected or not impact.claim:
            continue
        for route in impact.available:
            if not route.target or not route.target.unit:
                continue
            unit = route.target.unit
            inputs = inputs_by_reasoning[unit]
            if by_id[unit].get("use") == "combine" and inputs & other_inputs:
                other_inputs.update(inputs)
                other_inputs.add(impact.claim.unit)

    selected = [impact for impact in impacts if impact.affected]
    selected.extend(
        impact for impact in impacts if impact.claim and impact.claim.unit in other_inputs
    )
    for impact in selected:
        claim = impact.claim.unit if impact.claim else f"Claim {impact.claim_index + 1}"
        for state, routes in (
            ("Blocked", impact.lost),
            ("Still available", impact.available),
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
    records: RecordGraph,
    appraisal: Record,
    file: str,
    configuration: str,
) -> list[Record]:
    """Trace only the unit explicitly rejected by each adverse finding."""
    contexts: list[Record] = []
    arguments = records.round_arguments(appraisal)
    workspaces: dict[str, ArgumentWorkspace] = {}
    claim_sets = sorted(
        {
            records.records[key]["claim_set"]["id"]
            for key in arguments
            if key in records.records and "claim_set" in records.records[key]
        }
    )
    for index, finding in enumerate(appraisal.get("findings", [])):
        if "rejected" not in finding or finding.get("criterion_status") != "not-met":
            continue
        path = f"findings[{index}].rejected"
        for contract, choices in (
            ("logismos:claims@1", claim_sets),
            ("logismos:argument-graph@3", sorted(arguments)),
        ):
            contexts.append(
                {
                    "kind": "context",
                    "path": path,
                    "label": "Round",
                    "value": ", ".join(choices),
                    "choice_scope": {"contracts": [contract], "records": choices},
                }
            )
        rejected = finding["rejected"]
        if not isinstance(rejected, dict) or not rejected.get("id") or not rejected.get("unit"):
            continue
        try:
            failed = Target.parse(rejected)
            graphs = list(records.rejection_graphs(appraisal, rejected))
            if not graphs:
                raise ValueError(
                    f"{failed.unit} is not a premise or reasoning of the selected argument."
                )
            root = next(
                (p for p in Path(file).resolve().parents if (p / configuration).is_file()),
                None,
            )
            if root is None:
                raise ValueError(f"Cannot locate {configuration}.")
            for graph in graphs:
                if graph["id"] not in workspaces:
                    workspaces[graph["id"]] = load_argument_workspace(
                        root,
                        Target(id=graph["id"]),
                        config=root / configuration,
                    )
                impacts = workspaces[graph["id"]].support_impact(failed, include_unchanged=True)
                contexts.extend(_report(path, graph, failed, impacts))
        except (ValueError, OSError, KeyError) as error:
            contexts.append({"path": path, "severity": "error", "message": str(error)})
    return contexts
