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
