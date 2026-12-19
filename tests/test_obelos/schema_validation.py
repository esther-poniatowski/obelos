"""Schemas of the package, as the tests read them by the name of a record type."""

from pathlib import Path

from obelos import schemas
from obelos.records import Record

ROOT = Path(__file__).parents[2]
DOCUMENTS = schemas.documents()


def errors(kind: str, record: Record) -> list[str]:
    """Return the messages of the defects that the schema of a record type finds."""
    return [text for _, text in schemas.errors(f"obelos:{kind}@1", record)]
