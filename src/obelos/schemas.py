"""Validation of one record against the schema of its contract.

Two keywords of the schemas receive a meaning here. The keyword `x-rules` requires the items of a
list to differ by one key. The keyword `x-target-contract` names the types of record that an address
can cite, so the addresses of a record are found where its schema declares them.
"""

from collections.abc import Callable, Iterator
from functools import cache
from importlib.resources import files
from typing import Any, NamedTuple

import yaml
from anagraphe_read import ADDRESSING_ID, addressing_schema
from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import ValidationError, best_match
from jsonschema.validators import extend
from referencing import Registry
from referencing.jsonschema import DRAFT202012

from .records import Record, contract_of

MESSAGE_LENGTH = 200


class Omissions(NamedTuple):
    """Content that a record omits at its top, apart from its other defects."""

    fields: list[str]
    """Each required field absent, or each choice among them, such as `terms or symbols`."""
    defects: list[tuple[str, str]]
    """Each other defect, as `errors` returns it."""


class Link(NamedTuple):
    """Address written in a record, with the contracts that its target can have."""

    address: Record
    contracts: tuple[str, ...]


@cache
def documents() -> dict[str, Record]:
    """Return each schema by its file name, without the suffix `.v1` of a major 1."""
    folder = files(__package__) / "data" / "schemas"
    return {
        file.name.removesuffix(".schema.yml").removesuffix(".v1"): yaml.safe_load(
            file.read_text(encoding="utf-8")
        )
        for file in sorted(folder.iterdir(), key=lambda file: file.name)
        if file.name.endswith(".schema.yml")
    }


@cache
def contracts() -> dict[str, Record]:
    """Return the schema of each type of record, by contract."""
    return {
        document["properties"]["_schema"]["const"]: document
        for document in documents().values()
        if "properties" in document
    }


@cache
def _registry() -> Registry:
    """Return the schemas that the references of a schema can name."""
    schemas = [(document["$id"], document) for document in documents().values()]
    return Registry().with_resources(
        (identifier, DRAFT202012.create_resource(schema))
        for identifier, schema in [(ADDRESSING_ID, addressing_schema()), *schemas]
    )


def _with_keyword(keyword: str, function: Callable[..., Any], contract: str) -> Any:
    """Return the validator of a contract, extended by the meaning of one keyword."""
    validator = extend(Draft202012Validator, {keyword: function})  # type: ignore[no-untyped-call]
    return validator(contracts()[contract], registry=_registry(), format_checker=FormatChecker())


@cache
def _validator(contract: str) -> Any:
    """Return the validator of a contract, which also applies the keyword `x-rules`."""
    return _with_keyword("x-rules", _unique_by, contract)


def _value(item: Any, key: str) -> Any:
    """Return the value at a dotted key, or None."""
    for name in key.split("."):
        item = item.get(name) if isinstance(item, dict) else None
    return item


def _unique_by(_validator: Any, rules: Any, items: Any, _schema: Any) -> Iterator[ValidationError]:
    """Yield an error for each value that two items of a list share under the key of a rule."""
    for rule in rules:
        if rule["check"] != "unique-by" or not isinstance(items, list):
            continue
        values = [value for item in items if (value := _value(item, rule["key"])) is not None]
        repeated = [value for rank, value in enumerate(values) if value in values[:rank]]
        for value in repeated:
            yield ValidationError(f"two items have the {rule["key"]} {value}")


def _choice(branches: Any) -> str | None:
    """Return the alternatives of required fields that a list of branches states, or None.

    Examples
    --------
    >>> _choice([{"required": ["terms"]}, {"required": ["symbols", "dropped"]}])
    'terms or symbols and dropped'
    >>> _choice([{"const": "met"}]) is None
    True
    """
    if not all(isinstance(branch, dict) and set(branch) == {"required"} for branch in branches):
        return None
    return " or ".join(" and ".join(branch["required"]) for branch in branches)


def _branch_message(error: ValidationError) -> str | None:
    """Return a description of a value that satisfies no alternative of its schema."""
    branches: Any = error.validator_value
    if all("const" in branch for branch in branches):
        names = ", ".join(str(branch["const"]) for branch in branches)
        return f"{error.instance!r} is not one of: {names}"
    if (choice := _choice(branches)) is not None:
        return f"the fields must include {choice}"
    best = best_match([error])
    if best is None or best is error:
        return None
    # The caller names the field of the alternatives, so only a deeper field is named here.
    if best.json_path == error.json_path:
        return _message(best)
    return f"{best.json_path}: {_message(best)}"


def _message(error: ValidationError) -> str:
    """Return a description of an error without the content of the record."""
    text: str | None = error.message
    if error.validator in ("oneOf", "anyOf"):
        text = _branch_message(error)
    elif error.validator is None:
        text = "this field is not allowed here"
    elif error.validator == "contains":
        text = "no item of the list satisfies the required condition"
    text = text or error.message
    if len(text) > MESSAGE_LENGTH:
        return f"{text[:60]} ... {text[-100:]}"
    return text


def errors(contract: str, record: Record) -> list[tuple[str, str]]:
    """Return the defects that the schema of a contract finds in a record.

    Parameters
    ----------
    contract : str
        Contract of the record.
    record : Record
        Content of the record.

    Returns
    -------
    list of tuple of str
        The rule violated, `schema` or `unique`, and the place of the defect with its description.
    """
    return [_defect(error) for error in _reported(contract, record)]


def omissions(contract: str, record: Record) -> Omissions:
    """Return the required fields and the choices that a record omits at its top, and its defects.

    A field is omitted when a requirement at the top of the record names it and the record lacks
    it. A choice is omitted when the record satisfies none of the alternatives that each require
    fields. Every other error of the schema is a defect.

    Parameters
    ----------
    contract : str
        Contract of the record.
    record : Record
        Content of the record.

    Returns
    -------
    Omissions
        The omitted fields and choices in the order of the schema, and the other defects.
    """
    fields: list[str] = []
    defects: list[tuple[str, str]] = []
    for error in _reported(contract, record):
        names = _omitted(error)
        if names is None:
            defects.append(_defect(error))
        fields.extend(name for name in names or [] if name not in fields)
    return Omissions(fields, defects)


def _omitted(error: ValidationError) -> list[str] | None:
    """Return the fields or the choice that an error at the top of a record omits, or None."""
    if error.absolute_path or not isinstance(error.instance, dict):
        return None
    value: Any = error.validator_value
    if error.validator == "required":
        return [name for name in value if name not in error.instance]
    if error.validator in ("anyOf", "oneOf") and (choice := _choice(value)) is not None:
        satisfied = any(
            all(name in error.instance for name in branch["required"]) for branch in value
        )
        if not satisfied:
            return [choice]
    return None


def _reported(contract: str, record: Record) -> list[ValidationError]:
    """Return the errors of a record, without those that follow from a value of the wrong type.

    A value of the wrong type, such as a number in place of a mapping, satisfies each alternative
    that constrains only the fields of a mapping. The errors of these alternatives would name
    fields that the value cannot hold, so only the error of the type is kept at that place.
    """
    found = list(_validator(contract).iter_errors(record))
    mistyped = {error.json_path for error in found if error.validator == "type"}
    return [
        error
        for error in found
        if not (error.validator in ("oneOf", "anyOf") and error.json_path in mistyped)
    ]


def _defect(error: ValidationError) -> tuple[str, str]:
    """Return the rule violated by an error, and the place of the error with its description."""
    rule = "unique" if error.validator == "x-rules" else "schema"
    return rule, f"{error.json_path}: {_message(error)}"


def links(record: Record) -> list[Link]:
    """Return every address of a valid record, with the contracts admitted by its schema."""
    found: list[Link] = []

    def collect(_validator: Any, admitted: list[str], address: Any, _schema: Any) -> None:
        link = Link(address, tuple(admitted))
        if link not in found:
            found.append(link)

    validator = _with_keyword("x-target-contract", collect, contract_of(record))
    for _ in validator.iter_errors(record):
        pass
    return found


def admits(admitted: tuple[str, ...], contract: str) -> bool:
    """Return whether a list admits a contract.

    An entry without a major admits each major of its type.

    Examples
    --------
    >>> admits(("logismos:argument", "obelos:synopsis@1"), "logismos:argument@2")
    True
    >>> admits(("logismos:argument", "obelos:synopsis@1"), "obelos:synopsis@2")
    False
    """
    return contract in admitted or contract.split("@")[0] in admitted
