"""Records published as an example or written for the tests, grouped by situation."""

from obelos.record_files import read_records
from obelos.records import Record

from .schema_validation import ROOT

RECORDS = ROOT / "tests" / "records"
JOURNAL_EXAMPLE = ROOT / "examples" / "pooling-of-correlated-noise"


def load_situation(name: str) -> dict[str, Record]:
    """Return the records of a test situation, by identifier.

    The journal situation continues the published example.
    """
    paths = [JOURNAL_EXAMPLE] if name == "journal" else []
    found = read_records([*paths, RECORDS / f"{name}.yml"])
    assert not found.defects
    return {record["id"]: record for record in found.records}
