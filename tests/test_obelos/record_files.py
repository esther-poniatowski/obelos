"""Reading of the records published as examples or written for the tests."""

from collections.abc import Iterable
from pathlib import Path

import yaml

from .schema_validation import ROOT, Record

RECORDS = ROOT / "tests" / "records"
JOURNAL_EXAMPLE = ROOT / "examples" / "pooling-of-correlated-noise"
EXAMPLE_KINDS = ("source", "synopsis", "criteria-set", "mandate", "appraisal")


class Text(yaml.SafeLoader):
    """Loader that keeps a date as text, as JSON Schema reads it."""


Text.yaml_implicit_resolvers = {
    first: [(tag, pattern) for tag, pattern in resolvers if not tag.endswith(":timestamp")]
    for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load_file(path: Path) -> list[Record]:
    """Return every record of a file, whose records are separate YAML documents."""
    return list(yaml.load_all(path.read_text(encoding="utf-8"), Loader=Text))


def load_example(folder: Path, kinds: Iterable[str]) -> list[Record]:
    """Return the records of an example, which has one file per record."""
    return [record for kind in kinds for record in load_file(folder / f"{kind}.yml")]


def load_situation(name: str) -> dict[str, Record]:
    """Return the records of a test situation, by identifier.

    The journal situation continues the published example.
    """
    records = load_example(JOURNAL_EXAMPLE, EXAMPLE_KINDS) if name == "journal" else []
    records += load_file(RECORDS / f"{name}.yml")
    return {record["id"]: record for record in records}
