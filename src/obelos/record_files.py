"""Reading of the records stored in YAML files.

A file can hold several records, as separate YAML documents. A document is a record when its key
`_schema` names a contract of Obelos or of Logismos. Every other document is left out.

Obelos also ships criteria sets that every evaluation can cite. The function `with_shipped` adds
them to the records read from the files of an evaluation.
"""

from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from importlib.resources import files
from pathlib import Path
from typing import Any

import yaml

from .records import Defect, Record

RECORD_SUFFIXES = (".yml", ".yaml")
OWNERS = ("obelos", "logismos")


class RecordLoader(yaml.SafeLoader):  # pylint: disable=too-many-ancestors  # bases of PyYAML
    """Loader that keeps a date as text, as JSON Schema reads it, and refuses a repeated key."""

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
        """Return a mapping, after the check that no key is written twice.

        YAML readers usually keep the last value alone, so a judgment would be lost silently.
        """
        seen = set()
        for key, _ in node.value:
            if isinstance(key, yaml.ScalarNode):
                if key.value in seen:
                    message = f"the key {key.value} is written twice"
                    raise yaml.constructor.ConstructorError(None, None, message, key.start_mark)
                seen.add(key.value)
        return super().construct_mapping(node, deep=deep)


RecordLoader.yaml_implicit_resolvers = {
    first: [(tag, pattern) for tag, pattern in resolvers if not tag.endswith(":timestamp")]
    for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


@dataclass
class RecordSet:
    """Records read from files.

    Attributes
    ----------
    records : list of Record
        The records, in the order of their files.
    places : dict of str to list of Path
        The files that hold each identifier.
    defects : list of Defect
        The files that cannot be read, and the records without identifier.
    """

    records: list[Record] = field(default_factory=list)
    places: dict[str, list[Path]] = field(default_factory=lambda: defaultdict(list))
    defects: list[Defect] = field(default_factory=list)


def record_files(paths: Iterable[Path]) -> Iterator[Path]:
    """Yield each file once: the files named, and the YAML files of the folders named.

    A file or a subfolder whose name starts with a dot is left out of a folder.
    """
    seen = set()
    for path in paths:
        candidates = [path]
        if path.is_dir():
            candidates = sorted(
                file
                for file in path.rglob("*")
                if file.suffix in RECORD_SUFFIXES
                and file.is_file()
                and not any(part.startswith(".") for part in file.relative_to(path).parts)
            )
        for file in candidates:
            if file.resolve() not in seen:
                seen.add(file.resolve())
                yield file


def _is_record(document: Any) -> bool:
    """Return whether a document names a contract of Obelos or of Logismos."""
    return (
        isinstance(document, dict)
        and str(document.get("_schema")).split(":", maxsplit=1)[0] in OWNERS
    )


def read_records(paths: Iterable[Path]) -> RecordSet:
    """Return the records of files and of folders."""
    result = RecordSet()
    for path in record_files(paths):
        try:
            documents = list(yaml.load_all(path.read_text(encoding="utf-8"), Loader=RecordLoader))
        except (OSError, ValueError, yaml.YAMLError) as error:
            result.defects.append(Defect("file", str(path), " ".join(str(error).split())))
            continue
        for position, document in enumerate(documents, start=1):
            if not _is_record(document):
                continue
            if isinstance(document.get("id"), str):
                result.records.append(document)
                result.places[document["id"]].append(path)
            else:
                text = f"the record at position {position} has no identifier"
                result.defects.append(Defect("file", str(path), text))
    return result


def shipped_folder() -> Path:
    """Return the folder of the criteria sets that Obelos ships."""
    return Path(str(files(__package__) / "data" / "criteria"))


def with_shipped(found: RecordSet, folder: Path | None = None) -> RecordSet:
    """Return the records read, with the shipped criteria sets that no file read already holds.

    A file can hold a copy of a shipped set, such as the copy of a materialized package. An equal
    copy replaces the shipped set. A different copy stays beside it, so that the rule `unique`
    reports the two versions.

    Parameters
    ----------
    found : RecordSet
        The records read from the files of an evaluation.
    folder : Path, optional
        The folder of the shipped sets, by default the folder of the installed package.
    """
    read = {record["id"]: record for record in found.records}
    result = RecordSet(list(found.records), defaultdict(list, found.places), list(found.defects))
    shipped = read_records([folder or shipped_folder()])
    result.defects.extend(shipped.defects)
    for record in shipped.records:
        if read.get(record["id"]) == record:
            continue
        result.records.append(record)
        result.places[record["id"]].extend(shipped.places[record["id"]])
    return result
