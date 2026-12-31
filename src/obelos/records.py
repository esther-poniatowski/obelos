"""Form of a record and of a defect, shared by every module that reads or checks records."""

from typing import Any, NamedTuple

Record = dict[str, Any]


class Defect(NamedTuple):
    """Violation of one rule.

    Attributes
    ----------
    rule : str
        Label of the rule, as `obelos.check.RULES` defines it.
    record : str
        Identifier of the record concerned, or path of a file that cannot be read.
    text : str
        Description of the violation.
    """

    rule: str
    record: str
    text: str


def contract_of(record: Record) -> str:
    """Return the contract that a record names, such as `obelos:source@1`."""
    return str(record["_schema"])


def affected(finding: Record) -> list[Record] | None:
    """Return the targets that a finding affects, or None when it records no consequence.

    The consequence lists them under `affected` from `obelos:appraisal@3`, and under `weakened`
    in the earlier majors.

    >>> affected({"consequence": {"affected": []}}), affected({"consequence": {"weakened": [1]}})
    ([], [1])
    >>> affected({}) is None
    True
    """
    consequence = finding.get("consequence")
    if consequence is None:
        return None
    targets = consequence.get("affected", consequence.get("weakened"))
    return None if targets is None else list(targets)
