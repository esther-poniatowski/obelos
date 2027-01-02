"""Files of a new review or of a new venue, built from a declared set of records.

Each kind of scaffold is a file of the folder `data/scaffolds`, which lists the files of the kind.
Each entry gives the path of a file, the type of its record, and the fixed values of the record:
its identifier and its links to the other records of the set. A string of an entry can name a
value of the command between braces, such as `{name}`. The record receives the latest major of its
type among the schemas that Obelos ships, so a new major reaches every scaffold without an edit.

A scaffolded record omits each required field that it cannot fill, and each choice among required
fields, such as the question, the contributions or the main claims of a synopsis. The command
`check` lists them as the work that remains. Every other defect of a built record stops the
scaffold.
"""

import os
import re
from functools import cache
from importlib.resources import files
from pathlib import Path
from typing import Any, NamedTuple, TypedDict

import yaml

from anagraphe_read import addressing_schema

from .records import Record
from .schemas import contracts, documents, errors


class ScaffoldError(ValueError):
    """Value of the command that no scaffold admits, such as a name that is no identifier."""


class DeclarationError(RuntimeError):
    """Defect of a scaffold shipped by Obelos, such as a declared field unknown to its schema."""


class ExistingFiles(FileExistsError):
    """Files of a scaffold already present, which the command must not overwrite."""

    def __init__(self, paths: list[Path]) -> None:
        super().__init__(", ".join(str(path) for path in paths))
        self.paths = paths


class Entry(TypedDict):
    """Declaration of one file of a scaffold."""

    path: str
    type: str
    record: Record


class ScaffoldFile(NamedTuple):
    """Record of a scaffold, with its path relative to the output folder."""

    path: Path
    record: Record
    missing: list[str]
    """Each required field to fill, or each choice among them, such as `terms or symbols`."""


@cache
def _declarations() -> dict[str, list[Entry]]:
    """Return the entries of each kind of scaffold, by kind."""
    folder = files(__package__) / "data" / "scaffolds"
    return {
        file.name.removesuffix(".yml"): yaml.safe_load(file.read_text(encoding="utf-8"))
        for file in sorted(folder.iterdir(), key=lambda file: file.name)
        if file.name.endswith(".yml")
    }


def kinds() -> list[str]:
    """Return the kinds of scaffold that Obelos ships."""
    return list(_declarations())


def latest_contract(record_type: str) -> str:
    """Return the contract of the latest major of a type of record.

    Examples
    --------
    >>> latest_contract("obelos:assignment").startswith("obelos:assignment@")
    True
    """
    majors = [
        int(contract.split("@")[1])
        for contract in contracts()
        if contract.split("@")[0] == record_type
    ]
    if not majors:
        raise DeclarationError(f"Obelos ships no schema of the type {record_type}")
    return f"{record_type}@{max(majors)}"


def _identifier_pattern() -> str:
    """Return the pattern of an identifier, from the common schema of Obelos."""
    pattern: str = documents()["common"]["$defs"]["identifier"]["pattern"]
    return pattern


def _filled(value: Any, values: dict[str, str]) -> Any:
    """Return a value of a declaration, with each `{key}` of its strings replaced."""
    if isinstance(value, str):
        try:
            return value.format(**values)
        except (KeyError, IndexError, ValueError) as error:
            raise DeclarationError(f"the declared value {value!r} names no value given") from error
    if isinstance(value, list):
        return [_filled(item, values) for item in value]
    if isinstance(value, dict):
        return {key: _filled(item, values) for key, item in value.items()}
    return value


def _missing(contract: str, record: Record) -> list[str]:
    """Return the required fields and choices absent from a record, and stop at any other defect."""
    missing = []
    for rule, text in errors(contract, record):
        found = re.fullmatch(r"\$: '([^']+)' is a required property", text) or re.fullmatch(
            r"\$: the fields must include (.+)", text
        )
        if rule == "schema" and found:
            missing.append(found.group(1))
        else:
            raise DeclarationError(f"the record {record["id"]} would be invalid: {text}")
    return missing


def scaffold(kind: str, values: dict[str, str]) -> list[ScaffoldFile]:
    """Return the records of a kind of scaffold, built from the values of the command.

    Parameters
    ----------
    kind : str
        Kind of scaffold, such as `review` or `venue`.
    values : dict of str to str
        Value of each name between braces in the declaration of the kind. The value `name` must be
        an identifier: lowercase letters and digits, joined by single hyphens.

    Returns
    -------
    list of ScaffoldFile
        Each record in the order of the declaration, with the required fields and the choices
        among required fields that it omits.

    Raises
    ------
    ScaffoldError
        When the kind is unknown, the name is no identifier, or another value is no record
        identifier.
    DeclarationError
        When a declared record would be invalid, or names a value that the command does not give.
    """
    if kind not in _declarations():
        raise ScaffoldError(f"no scaffold of the kind {kind}")
    name = values.get("name", "")
    if not re.fullmatch(_identifier_pattern(), name):
        raise ScaffoldError(
            f"the name {name!r} must hold lowercase letters and digits, joined by single hyphens"
        )
    record_id = addressing_schema()["$defs"]["record-id"]["pattern"]
    for key, value in values.items():
        if key != "name" and not re.match(record_id, value):
            raise ScaffoldError(f"the {key} {value!r} is no record identifier")
    built = []
    for entry in _declarations()[kind]:
        contract = latest_contract(entry["type"])
        record: Record = {"_schema": contract, **_filled(entry["record"], values)}
        built.append(
            ScaffoldFile(Path(_filled(entry["path"], values)), record, _missing(contract, record))
        )
    return built


def dump(record: Record) -> str:
    """Return the YAML text of a record, in the order of its keys."""
    text: str = yaml.safe_dump(record, sort_keys=False, allow_unicode=True)
    return text


def write(built: list[ScaffoldFile], folder: Path, force: bool = False) -> list[Path]:
    """Write the records of a scaffold below a folder, and return the paths written.

    Each file is first written beside its target, under a temporary name, and the targets receive
    their content only once every file is written. A failure therefore leaves no file of the
    scaffold behind.

    Raises
    ------
    ExistingFiles
        When a file of the scaffold exists and `force` is false. No file is written then.
    OSError
        When a file cannot be written, such as a target that is a folder. No file is written then.
    """
    paths = [folder / item.path for item in built]
    existing = [path for path in paths if path.exists() or path.is_symlink()]
    if existing and not force:
        raise ExistingFiles(existing)
    for path in paths:
        if path.is_dir():
            raise IsADirectoryError(f"{path} is a folder")
    staged: list[Path] = []
    try:
        for path, item in zip(paths, built, strict=True):
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary = path.with_name(f".{path.name}.scaffold")
            temporary.write_text(dump(item.record), encoding="utf-8")
            staged.append(temporary)
    except OSError:
        for temporary in staged:
            temporary.unlink(missing_ok=True)
        raise
    for temporary, path in zip(staged, paths, strict=True):
        os.replace(temporary, path)
    return paths
