"""Schemas of the package, as the tests read them by the name of a record type."""

from pathlib import Path

from obelos import schemas
from obelos.records import Record

ROOT = Path(__file__).parents[2]
DOCUMENTS = schemas.documents()


def errors(kind: str, record: Record) -> list[str]:
    """Return the messages of the defects that the schema of a record type finds.

    The schema is the major that the record names, or major 1 when the record names no contract
    of that type.
    """
    contract = record.get("_schema")
    if not (isinstance(contract, str) and contract.split("@")[0] == f"obelos:{kind}"):
        contract = f"obelos:{kind}@1"
    return [text for _, text in schemas.errors(contract, record)]
