"""Validation of a record against the schema of its type, for the tests."""

from pathlib import Path
from typing import Any

import yaml
from anagraphe_read import ADDRESSING_ID, addressing_schema
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry
from referencing.jsonschema import DRAFT202012

ROOT = Path(__file__).parents[2]
SCHEMAS = ROOT / "src" / "obelos" / "data" / "schemas"

Record = dict[str, Any]

DOCUMENTS: dict[str, Record] = {
    path.name.removesuffix(".v1.schema.yml"): yaml.safe_load(path.read_text(encoding="utf-8"))
    for path in sorted(SCHEMAS.glob("*.schema.yml"))
}
REGISTRY: Registry = Registry().with_resources(
    [(ADDRESSING_ID, DRAFT202012.create_resource(addressing_schema()))]
    + [(doc["$id"], DRAFT202012.create_resource(doc)) for doc in DOCUMENTS.values()]
)


def errors(kind: str, record: Record) -> list[str]:
    """Return the messages of the defects that the schema of a record type finds."""
    validator = Draft202012Validator(
        DOCUMENTS[kind], registry=REGISTRY, format_checker=FormatChecker()
    )
    return [f"{error.json_path}: {error.message}" for error in validator.iter_errors(record)]
