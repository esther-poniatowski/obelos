"""Read-only links from a finding to the reasonings that support each target claim."""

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
    return _finding_items(value, file, review_root, restrict_choices=False)


def finding_context(
    value: Record,
    *,
    file: str,
    review_root: str | Path | None = None,
    configuration: str = "anagraphe.yml",
    **_context: object,
) -> list[Record]:
    """Supply round-specific choices, links and an optional conditional impact report."""
    return _finding_items(
        value,
        file,
        review_root,
        restrict_choices=True,
        configuration=configuration,
    )


def _finding_items(
    value: Record,
    file: str,
    review_root: str | Path | None,
    *,
    restrict_choices: bool,
    configuration: str = "anagraphe.yml",
) -> list[Record]:
    if not value.get("id") or not value.get("findings"):
        return []
    folder = _review_folder(Path(file).resolve(), review_root)
    records = read_records([folder])
    if records.defects:
        raise ValueError(records.defects[0].text)
    graph = RecordGraph([value, *(r for r in records.records if r["id"] != value["id"])])
    contexts = []
    main = value.get("part_of", {}).get("id")
    if "part_of" in value and main not in graph.records:
        return [
            {
                "path": "part_of",
                "severity": "error",
                "message": f"Missing main appraisal {main} in this review.",
            }
        ]
    arguments = graph.round_arguments(value)
    missing = sorted(arguments - graph.records.keys())
    claim_sets = sorted(
        {
            record["claim_set"]["id"]
            for key in arguments
            if (record := graph.records.get(key)) is not None
            and contract_of(record) == "logismos:argument-graph@3"
            and record.get("claim_set", {}).get("id")
        }
    )
    for index, finding in enumerate(value.get("findings", [])):
        target = finding.get("target", {})
        prefix = f"findings[{index}].target"
        fields = []
        if "element" in target:
            fields.append((f"{prefix}.element", target["element"]))
        for position, row in enumerate(target.get("claims", [])):
            if isinstance(row, dict):
                fields.append((f"{prefix}.claims[{position}].claim", row.get("claim")))
        for path, claim in fields:
            claim_row = "claims" in target
            if restrict_choices and arguments:
                contexts.append(
                    {
                        "kind": "context",
                        "path": path,
                        "label": "Claim sets",
                        "value": ", ".join(claim_sets),
                        "choice_scope": {"contracts": ["logismos:claims@1"], "records": claim_sets},
                    }
                )
                if not claim_row:
                    contexts.append(
                        {
                            "kind": "context",
                            "path": path,
                            "label": "Arguments",
                            "value": ", ".join(sorted(arguments)),
                            "choice_scope": {
                                "contracts": ["logismos:argument-graph", "logismos:argument"],
                                "records": sorted(arguments),
                            },
                        }
                    )
                if missing:
                    contexts.append(
                        {
                            "path": path,
                            "severity": "error",
                            "message": f"Missing argument graph selected by the round: {', '.join(missing)}.",
                        }
                    )
                    continue
            if not isinstance(claim, dict) or not claim.get("id") or not claim.get("unit"):
                continue
            source = graph.records.get(claim["id"])
            if source is None:
                continue
            if (
                restrict_choices
                and arguments
                and contract_of(source).split("@")[0]
                in {"logismos:argument-graph", "logismos:argument"}
                and claim["id"] not in arguments
            ):
                contexts.append(
                    {
                        "path": path,
                        "severity": "error",
                        "message": f"The round does not select the argument {claim['id']}.",
                    }
                )
                continue
            if contract_of(source) != "logismos:claims@1":
                continue
            if restrict_choices and arguments and claim["id"] not in claim_sets:
                contexts.append(
                    {
                        "path": path,
                        "severity": "error",
                        "message": f"The selected argument does not use the claim set {claim['id']}.",
                    }
                )
                continue
            if not any(row.get("id") == claim["unit"] for row in source.get("claims", [])):
                if claim_row:
                    contexts.append(
                        {
                            "path": path,
                            "severity": "error",
                            "message": f"Unknown claim {claim['unit']} in {claim['id']}.",
                        }
                    )
                continue
            if missing:
                contexts.append(
                    {
                        "path": path,
                        "severity": "error",
                        "message": f"Missing argument graph selected by the round: {', '.join(missing)}.",
                    }
                )
                continue
            for argument, reasoning in graph.supporting_reasonings(
                claim, value, require_round=True
            ):
                label = reasoning["id"]
                if "method" in reasoning:
                    label += " · " + reasoning["method"]
                contexts.append(
                    {
                        "kind": "context",
                        "path": path,
                        "label": "Supporting reasonings",
                        "value": label,
                        "target": {"id": argument["id"], "unit": reasoning["id"]},
                    }
                )
    if restrict_choices and any("rejected" in finding for finding in value["findings"]):
        from .finding_impact import impact_context

        contexts.extend(impact_context(graph, value, file, configuration))
    return contexts
