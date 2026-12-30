"""Read-only links from a finding to the reasonings that support its claim."""

from pathlib import Path

from .record_files import read_records
from .record_graph import RecordGraph
from .records import Record, contract_of


def _review_folder(path: Path, root: str | Path | None) -> Path:
    if root is None:
        return path.parent
    folder = Path(root)
    if not folder.is_absolute():
        # A vault setting names a collection relative to an ancestor of the open file.
        for parent in path.parents:
            candidate = (parent / folder).resolve()
            if path.is_relative_to(candidate):
                return candidate
        raise ValueError(f"{path} lies outside the review collection {folder}.")
    folder = folder.resolve()
    if not path.is_relative_to(folder):
        raise ValueError(f"{path} lies outside the review folder {folder}.")
    return folder


def support_links(
    value: Record, *, file: str, review_root: str | Path | None = None, **_context: object
) -> list[Record]:
    """Resolve the open appraisal against the saved records of its review.

    The instance supplied by the editor takes precedence over its saved copy.
    A part file uses the main appraisal's round. Set review_root to the absolute
    review folder or a collection path relative to an ancestor of the open file.
    """
    if not value.get("id") or not value.get("findings"):
        return []
    folder = _review_folder(Path(file).resolve(), review_root)
    records = read_records([folder])
    if records.defects:
        raise ValueError(records.defects[0].text)
    graph = RecordGraph(
        [value, *(r for r in records.records if r["id"] != value["id"])]
    )
    contexts = []
    main = value.get("part_of", {}).get("id")
    if "part_of" in value and main not in graph.records:
        return [{
            "path": "part_of", "severity": "error",
            "message": f"Missing main appraisal {main} in this review.",
        }]
    missing = sorted(graph.round_arguments(value) - graph.records.keys())
    for index, finding in enumerate(value.get("findings", [])):
        claim = finding.get("target", {}).get("element")
        if not isinstance(claim, dict) or not claim.get("id") or not claim.get("unit"):
            continue
        source = graph.records.get(claim["id"])
        if source is None or contract_of(source) != "logismos:claims@1":
            continue
        if not any(row.get("id") == claim["unit"] for row in source.get("claims", [])):
            continue
        if missing:
            contexts.append({
                "path": f"findings[{index}].target.element", "severity": "error",
                "message": f"Missing argument graph selected by the round: {', '.join(missing)}.",
            })
            continue
        for argument, reasoning in graph.supporting_reasonings(claim, value, require_round=True):
            label = reasoning["id"]
            if "method" in reasoning:
                label += " · " + reasoning["method"]
            contexts.append({
                "kind": "context",
                "path": f"findings[{index}].target.element",
                "label": "Supporting reasonings",
                "value": label,
                "target": {"id": argument["id"], "unit": reasoning["id"]},
            })
    return contexts
