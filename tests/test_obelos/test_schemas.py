"""Tests of the record schemas: the example of the record model, and one planted defect per rule."""

import re
from collections.abc import Callable, Iterator
from copy import deepcopy
from urllib.parse import urljoin
from typing import Any

import pytest
import yaml
from anagraphe_read import ADDRESSING_ID, addressing_schema
from jsonschema import Draft202012Validator

from obelos import schemas
from obelos.records import Record
from obelos.scaffold import scaffold

from .schema_validation import DOCUMENTS, ROOT, errors

RECORD_MODEL = ROOT / "docs" / "internals" / "record-model.md"

Edit = Callable[[Record], object]


def documented_records() -> dict[str, Record]:
    """Return the example of the record model, completed with the heading fields of each record."""
    blocks = re.findall(r"```yaml\n(.*?)```", RECORD_MODEL.read_text(encoding="utf-8"), re.DOTALL)
    source, criteria_set, mandate, appraisal = (yaml.safe_load(block) for block in blocks)
    return {
        "source": {
            "_schema": "obelos:source@3",
            "id": "source.invented-work.submitted",
            "title": "An invented work",
            "version": {"label": "submitted manuscript", "date": "2026-12-19"},
            **source,
        },
        "criteria-set": {
            "_schema": "obelos:criteria-set@2",
            "id": "criteria.theoretical-work",
            "title": "Criteria for theoretical works",
            **criteria_set,
        },
        "mandate": {
            "_schema": "obelos:mandate@2",
            "id": "mandate.invented-decision",
            "decision": "Whether to use the result in a project.",
            "scope": "The derivation and the simulations.",
            **mandate,
        },
        "appraisal": {
            "_schema": "obelos:appraisal@5",
            "id": "appraisal.invented-work",
            "source": {"id": "source.invented-work.submitted"},
            "mandate": {"id": "mandate.invented-decision"},
            "evaluator": "Invented evaluator",
            **appraisal,
        },
    }


RECORDS = documented_records()
PART: Record = {
    "_schema": "obelos:appraisal@5",
    "id": "appraisal.invented-work.supplement",
    "part_of": {"id": "appraisal.invented-work"},
    "findings": RECORDS["appraisal"]["findings"],
}
SCALE = [
    {"grade": "partial", "definition": "Some scripts are public."},
    {"grade": "complete", "definition": "Every script is public."},
]


@pytest.mark.parametrize("name", DOCUMENTS)
def test_schema_is_valid(name: str) -> None:
    Draft202012Validator.check_schema(DOCUMENTS[name])


@pytest.mark.parametrize("kind", RECORDS)
def test_documented_example_is_valid(kind: str) -> None:
    assert not errors(kind, RECORDS[kind])


def _finding(**fields: Any) -> Edit:
    return lambda r: r["findings"][0].update(fields)


def _element(**target: str) -> Edit:
    return lambda r: r["findings"][0]["target"].update(element=target)


def _consequence(**fields: Any) -> Edit:
    return lambda r: r["findings"][0]["consequence"].update(fields)


def _follow_up(**entry: Any) -> Edit:
    """Add one follow-up entry, with a reason unless the entry cites a finding."""
    reason = {} if "findings" in entry else {"reason": "The text changed."}
    return lambda r: r.update(previous={"id": "appraisal.earlier"}, follow_up=[{**reason, **entry}])


EARLIER = {"id": "appraisal.earlier", "unit": "wrong-sign"}
COMMENT = {"document": "Earlier report", "source_label": "2", "quotation": "The sign is wrong."}

VALID: dict[str, tuple[str, Edit]] = {
    "passage-without-source-label": (
        "source",
        lambda r: r["passages"].append({"id": "choice-of-learning-rate", "type": "paragraph"}),
    ),
    "undecided-finding-with-question": (
        "appraisal",
        lambda r: r["findings"][0].update(
            criterion_status="undecided", questions=["meaning-of-error-bars"]
        ),
    ),
    "location-in-another-work": (
        "appraisal",
        lambda r: r["findings"][0]["reasons"][0].update(
            evidence=[{"work": {"citation": "invented2020", "location": "Theorem 2"}}]
        ),
    ),
    "whole-work-target": (
        "appraisal",
        lambda r: r["findings"][0].update(target={"whole_work": True}),
    ),
    "claim-target": (
        "appraisal",
        _element(id="argument.capacity", unit="Capacity_at-every-size"),
    ),
    "claim-target-without-passage": (
        "appraisal",
        _finding(target={"element": {"id": "argument.capacity", "unit": "capacity"}}),
    ),
    "step-target": (
        "appraisal",
        _element(id="derivation.capacity", unit="neglect-of-term"),
    ),
    "dismissed-concern": (
        "appraisal",
        lambda r: r["concerns"].append(
            {
                "id": "missing-seed",
                "target": {"whole_work": True},
                "doubt": "No seed is stated.",
                "status": "dismissed",
                "reason": "The supplement states the seed.",
            }
        ),
    ),
    "answered-question": (
        "appraisal",
        lambda r: r["questions"][0].update(
            status="answered",
            answer="The bars show the variability across networks.",
            evidence=[{"reply": "First reply of the authors, under the second comment."}],
        ),
    ),
    "link-to-an-argument": (
        "appraisal",
        lambda r: r["findings"][0]["reasons"][0].update(
            argument={"id": "derivation.capacity.small-size"},
            evidence=[{"check": "A direct evaluation gives 0.5."}],
        ),
    ),
    "grade-without-status": (
        "appraisal",
        lambda r: r["criterion_results"].__setitem__(
            1, {"criterion": "code-availability", "grade": "partial", "reason": "One script."}
        ),
    ),
    "finding-of-another-file": (
        "appraisal",
        lambda r: r["criterion_results"][0].update(
            linked_findings=[{"id": "appraisal.invented-work.supplement", "unit": "wrong-sign"}]
        ),
    ),
    "criterion-with-scale": (
        "criteria-set",
        lambda r: r["criteria"][1].update(scale=SCALE),
    ),
    "grade-with-a-label-alone": (
        "criteria-set",
        lambda r: r["criteria"][1].update(
            scale=[SCALE[0], {"grade": "half", "source_label": "2.5"}]
        ),
    ),
    "consequence-without-affected-claim": ("appraisal", _consequence(affected=[])),
    "consequence-without-statement": (
        "appraisal",
        lambda r: r["findings"][0]["consequence"].pop("statement"),
    ),
    "coverage-of-one-part": (
        "appraisal",
        lambda r: r.update(
            coverage=[{"target": {"whole_work": True}, "extent": "partly-examined", "note": "No."}]
        ),
    ),
    "follow-up-of-a-point": ("appraisal", _follow_up(point=EARLIER, status="addressed")),
    "follow-up-of-a-foreign-comment": (
        "appraisal",
        _follow_up(comment=COMMENT, status="withdrawn"),
    ),
    "minimum-grade": ("mandate", lambda r: r["criteria"][1].update(threshold="complete")),
}


@pytest.mark.parametrize("case", VALID)
def test_admitted_variant_is_valid(case: str) -> None:
    kind, edit = VALID[case]
    record = deepcopy(RECORDS[kind])
    edit(record)
    assert not errors(kind, record)


def test_part_file_is_valid() -> None:
    assert not errors("appraisal", PART)


def _passage(**fields: Any) -> Edit:
    return lambda r: r["passages"][0].update(fields)


FOR = {"stance": "for", "statement": "It holds.", "evidence": [{"check": "Recomputed."}]}
AGAINST = {**FOR, "stance": "against"}

# Each defect names the record type, the edit that plants it, and the field where it is reported.
# The validator reports a missing or forbidden field at the object that holds it.
DEFECTS: dict[str, tuple[str, Edit, str]] = {
    "source-without-version": ("source", lambda r: r.pop("version"), "$"),
    "source-with-invalid-date": (
        "source",
        lambda r: r["version"].update(date="December"),
        "$.version.date",
    ),
    "criterion-without-test": (
        "criteria-set",
        lambda r: r["criteria"][0].pop("test"),
        "$.criteria[0]",
    ),
    "support-types-of-a-whole-work": (
        "criteria-set",
        lambda r: r["criteria"][1]["object"].update(support_types=["numerical"]),
        "$.criteria[1].object",
    ),
    "prior-work-requirement-as-text": (
        "criteria-set",
        lambda r: r["criteria"][1].update(cites_prior_work="yes"),
        "$.criteria[1].cites_prior_work",
    ),
    "scale-of-one-grade": (
        "criteria-set",
        lambda r: r["criteria"][1].update(scale=SCALE[:1]),
        "$.criteria[1].scale",
    ),
    "criterion-without-weight": (
        "mandate",
        lambda r: r["criteria"][0].pop("weight"),
        "$.criteria[0]",
    ),
    "criterion-without-its-set": (
        "mandate",
        lambda r: r["criteria"][0].update(criterion={"id": "criteria.theoretical-work"}),
        "$.criteria[0].criterion",
    ),
    "passage-without-identifier": (
        "source",
        lambda r: r["passages"][0].pop("id"),
        "$.passages[0]",
    ),
    "identifier-with-spaces": (
        "source",
        _passage(id="choice of the learning rate"),
        "$.passages[0].id",
    ),
    "unquoted-source-label": (
        "source",
        _passage(source_label=12),
        "$.passages[0].source_label",
    ),
    "passage-described-in-a-target": (
        "appraisal",
        lambda r: r["questions"][0].update(
            target={"passage": {"type": "figure", "source_label": "4"}}
        ),
        "$.questions[0].target",
    ),
    "empty-target": ("appraisal", _finding(target={}), "$.findings[0].target"),
    "argument-without-its-unit": (
        "appraisal",
        _element(id="argument.capacity"),
        "$.findings[0].target",
    ),
    "claim-without-its-record": (
        "appraisal",
        lambda r: r["findings"][0]["target"].update(claim="capacity-at-every-size"),
        "$.findings[0].target",
    ),
    "settled-finding-with-question": (
        "appraisal",
        _finding(questions=["meaning-of-error-bars"]),
        "$.findings[0]",
    ),
    "confirmed-concern-without-finding": (
        "appraisal",
        lambda r: r["concerns"][0].pop("findings"),
        "$.concerns[0]",
    ),
    "dismissed-concern-without-reason": (
        "appraisal",
        lambda r: (r["concerns"][0].pop("findings"), r["concerns"][0].update(status="dismissed")),
        "$.concerns[0]",
    ),
    "open-concern-with-finding": (
        "appraisal",
        lambda r: r["concerns"][0].update(status="open"),
        "$.concerns[0]",
    ),
    "answered-question-without-answer": (
        "appraisal",
        lambda r: r["questions"][0].update(status="answered"),
        "$.questions[0]",
    ),
    "open-question-with-answer": (
        "appraisal",
        lambda r: r["questions"][0].update(answer="Across networks."),
        "$.questions[0]",
    ),
    "finding-with-status-of-a-result": (
        "appraisal",
        _finding(criterion_status="not-assessed"),
        "$.findings[0].criterion_status",
    ),
    "finding-without-reason": (
        "appraisal",
        lambda r: (r["findings"][0].pop("weighing"), r["findings"][0].update(reasons=[])),
        "$.findings[0].reasons",
    ),
    "reason-without-evidence": (
        "appraisal",
        lambda r: r["findings"][0]["reasons"][0].pop("evidence"),
        "$.findings[0].reasons[0]",
    ),
    "objection-without-consequence": (
        "appraisal",
        lambda r: r["findings"][0].pop("consequence"),
        "$.findings[0]",
    ),
    "consequence-without-affected-list": (
        "appraisal",
        lambda r: r["findings"][0]["consequence"].pop("affected"),
        "$.findings[0].consequence",
    ),
    "grade-without-definition-or-label": (
        "criteria-set",
        lambda r: r["criteria"][1].update(scale=[SCALE[0], {"grade": "half"}]),
        "$.criteria[1].scale[1]",
    ),
    "extent-without-target": (
        "appraisal",
        lambda r: r.update(coverage=[{"extent": "examined"}]),
        "$.coverage[0]",
    ),
    "follow-up-without-point": ("appraisal", _follow_up(status="addressed"), "$.follow_up[0]"),
    "follow-up-of-a-point-and-a-comment": (
        "appraisal",
        _follow_up(point=EARLIER, comment=COMMENT, status="addressed"),
        "$.follow_up[0]",
    ),
    "partly-addressed-without-finding": (
        "appraisal",
        _follow_up(point=EARLIER, status="partly-addressed"),
        "$.follow_up[0]",
    ),
    "foreign-comment-left-open-without-finding": (
        "appraisal",
        _follow_up(comment=COMMENT, status="not-addressed"),
        "$.follow_up[0]",
    ),
    "part-file-with-previous": (
        "appraisal",
        lambda r: (
            [r.pop(key) for key in ("source", "mandate", "evaluator", "criterion_results")],
            r.update(part_of={"id": "appraisal.main"}, previous={"id": "appraisal.earlier"}),
        ),
        "$",
    ),
    "opposite-reasons-without-weighing": (
        "appraisal",
        lambda r: r["findings"][0].pop("weighing"),
        "$.findings[0]",
    ),
    "confirmation-with-consequence": (
        "appraisal",
        lambda r: (
            r["findings"][0].pop("weighing"),
            r["findings"][0].update(reasons=[FOR], criterion_status="met"),
        ),
        "$.findings[0]",
    ),
    "weighing-of-one-stance": (
        "appraisal",
        _finding(reasons=[AGAINST]),
        "$.findings[0]",
    ),
    "objection-without-reason-against": (
        "appraisal",
        lambda r: (r["findings"][0].pop("weighing"), r["findings"][0].update(reasons=[FOR])),
        "$.findings[0].reasons",
    ),
    "confirmation-without-reason-for": (
        "appraisal",
        lambda r: (
            [r["findings"][0].pop(key) for key in ("weighing", "consequence")],
            r["findings"][0].update(reasons=[AGAINST], criterion_status="met"),
        ),
        "$.findings[0].reasons",
    ),
    "finding-without-title": (
        "appraisal",
        lambda r: r["findings"][0].pop("title"),
        "$.findings[0]",
    ),
    "question-without-title": (
        "appraisal",
        lambda r: r["questions"][0].pop("title"),
        "$.questions[0]",
    ),
    "result-without-status-or-grade": (
        "appraisal",
        lambda r: r["criterion_results"][0].pop("criterion_status"),
        "$.criterion_results[0]",
    ),
    "result-without-finding-or-reason": (
        "appraisal",
        lambda r: r["criterion_results"][1].pop("reason"),
        "$.criterion_results[1]",
    ),
    "unassessed-result-with-finding": (
        "appraisal",
        lambda r: r["criterion_results"][1].update(findings=["uncontrolled-error-at-small-size"]),
        "$.criterion_results[1]",
    ),
    "outcome-without-reason": (
        "appraisal",
        lambda r: r.update(outcome={"conclusion": "Do not use the result."}),
        "$.outcome",
    ),
    "main-file-without-mandate": ("appraisal", lambda r: r.pop("mandate"), "$"),
    "part-file-with-criterion-results": (
        "appraisal",
        lambda r: (
            [r.pop(key) for key in ("source", "mandate", "evaluator")],
            r.update(part_of={"id": "appraisal.main"}),
        ),
        "$",
    ),
    "unknown-field": ("appraisal", lambda r: r.update(verdict="pass"), "$"),
}


@pytest.mark.parametrize("case", DEFECTS)
def test_planted_defect_is_reported(case: str) -> None:
    kind, edit, location = DEFECTS[case]
    record = deepcopy(RECORDS[kind])
    edit(record)
    found = errors(kind, record)
    assert found
    assert {message.split(": ", 1)[0] for message in found} == {location}


def _latest_majors() -> dict[str, str]:
    """Return the latest contract of each record type of Obelos, by the type without its major."""
    latest: dict[str, str] = {}
    for contract in schemas.contracts():
        family, major = contract.split("@")
        if family not in latest or int(major) > int(latest[family].split("@")[1]):
            latest[family] = contract
    return latest


def _admitted_lists(schema: Record) -> list[list[str]]:
    """Return every list of admitted contracts that a schema reaches, through its references."""
    by_id = {document["$id"]: document for document in DOCUMENTS.values()}
    found: list[list[str]] = []
    seen: set[tuple[int, str]] = set()

    def visit(node: Any, document: Record) -> None:
        if isinstance(node, list):
            for value in node:
                visit(value, document)
        if not isinstance(node, dict):
            return
        if "x-target-contract" in node:
            found.append(node["x-target-contract"])
        reference = node.get("$ref", "")
        base, _, pointer = reference.partition("#")
        target = document if not base else by_id.get(urljoin(document["$id"], base))
        if reference and target is not None and (id(target), pointer) not in seen:
            seen.add((id(target), pointer))
            part: Any = target
            for key in filter(None, pointer.split("/")):
                part = part[int(key)] if isinstance(part, list) else part[key]
            visit(part, target)
        for key, value in node.items():
            if key != "$ref":
                visit(value, document)

    visit(schema, schema)
    return found


@pytest.mark.parametrize("citing", sorted(_latest_majors().values()))
def test_the_latest_major_admits_the_latest_major_of_each_cited_type(citing: str) -> None:
    """A cited record of the latest major of its type can be cited by each latest major."""
    latest = _latest_majors()
    for admitted in _admitted_lists(schemas.contracts()[citing]):
        for family in {entry.split("@")[0] for entry in admitted if entry.startswith("obelos:")}:
            assert schemas.admits(tuple(admitted), latest[family]), (citing, admitted)


@pytest.mark.parametrize("citing", sorted(_latest_majors().values()))
def test_the_latest_major_names_each_type_of_obelos_without_a_major(citing: str) -> None:
    """A major published after ADR 0009 names each cited type of Obelos without a major."""
    for admitted in _admitted_lists(schemas.contracts()[citing]):
        assert not [entry for entry in admitted if entry.startswith("obelos:") and "@" in entry]


#: Proper nouns that keep their capital at the start of a title or a description.
PROPER_NOUNS = {"Obelos", "Logismos", "Metaplasmos", "Anagraphe", "Ekphrasis", "Markdown", "LaTeX"}
#: Keywords whose strings are data of a record, not the wording of the schema.
DATA_KEYWORDS = {"examples", "default", "const", "enum"}


def _latest_documents() -> list[str]:
    """Return the name of the latest major of each schema file, the shared definitions included."""
    latest: dict[str, tuple[int, str]] = {}
    for name in DOCUMENTS:
        family, _, major = name.partition(".v")
        rank = int(major or 1)
        if family not in latest or rank > latest[family][0]:
            latest[family] = (rank, name)
    return sorted(name for _, name in latest.values())


def _annotations(node: Any, path: str = "") -> Iterator[tuple[str, str]]:
    """Yield the place and the text of each title and description, outside the data keywords."""
    if isinstance(node, list):
        for index, item in enumerate(node):
            yield from _annotations(item, f"{path}/{index}")
    elif isinstance(node, dict):
        for key, value in node.items():
            if key in DATA_KEYWORDS:
                continue
            if key in ("title", "description") and isinstance(value, str):
                yield f"{path}/{key}", value
            else:
                yield from _annotations(value, f"{path}/{key}")


def _wording_defects(text: str) -> list[str]:
    """Return the defects of a label or a gloss: capital initial, final period, two sentences."""
    defects = []
    for part in text.split("; "):
        word = part.split(" ", 1)[0]
        if word[:1].isupper() and not (
            word in PROPER_NOUNS or (len(word) > 1 and word.isupper()) or word.startswith("`")
        ):
            defects.append("capital")
    if text.endswith("."):
        defects.append("period")
    if re.search(r"[a-z)]\. [A-Z]", text):
        defects.append("two sentences")
    return defects


@pytest.mark.parametrize("name", _latest_documents())
def test_the_latest_major_writes_titles_as_labels_and_descriptions_as_glosses(name: str) -> None:
    """Each title and description opens in lowercase, ends without a period, holds one sentence."""
    found = [
        (place, text, defects)
        for place, text in _annotations(DOCUMENTS[name])
        if (defects := _wording_defects(text))
    ]
    assert not found, found[:5]


MISTYPED = [
    ("obelos:appraisal@4", "follow_up"),
    ("obelos:appraisal@5", "follow_up"),
    ("obelos:round@4", "changes"),
    ("obelos:round@5", "changes"),
]


@pytest.mark.parametrize(("contract", "field"), MISTYPED)
def test_a_value_of_the_wrong_type_among_alternatives_reports_only_its_type(
    contract: str, field: str
) -> None:
    """A number in place of a mapping satisfies every alternative, which adds no message."""
    record = {"_schema": contract, "id": "record.invented", field: [123]}
    place = f"$.{field}[0]"
    found = [text for _, text in schemas.errors(contract, record) if text.startswith(place)]
    assert found == [f"{place}: 123 is not of type 'object'"]


def test_omissions_list_required_fields_and_choices_at_the_top_in_schema_order() -> None:
    """A record without content lists each absent field and the choice among content fields."""
    mandate = schemas.omissions("obelos:mandate@2", {"_schema": "obelos:mandate@2", "id": "m.x"})
    assert mandate == schemas.Omissions(["decision", "scope", "criteria"], [])
    synopsis = {"_schema": "obelos:synopsis@3", "id": "s.x", "source": {"id": "source.x"}}
    choice = "question or contributions or main_claims or dropped"
    assert schemas.omissions("obelos:synopsis@3", synopsis) == schemas.Omissions([choice], [])


def test_a_required_field_below_the_top_is_a_defect_and_no_omission() -> None:
    """Only the top of a record can be left for the reviewer to fill."""
    record = {"_schema": "obelos:synopsis@3", "id": "s.x", "source": {}, "question": {}}
    found = schemas.omissions("obelos:synopsis@3", record)
    assert found.fields == []
    assert found.defects


def test_a_record_that_satisfies_two_exclusive_choices_is_a_defect(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A choice is omitted only when no alternative is satisfied."""
    schema = {"type": "object", "oneOf": [{"required": ["a"]}, {"required": ["b"]}]}
    monkeypatch.setattr(schemas, "_validator", lambda _contract: Draft202012Validator(schema))
    assert schemas.omissions("any", {}) == schemas.Omissions(["a or b"], [])
    both = schemas.omissions("any", {"a": 1, "b": 2})
    assert both.fields == [] and len(both.defects) == 1


def test_alternatives_that_constrain_values_at_the_top_are_a_defect(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only alternatives that each require fields state a choice to fill."""
    schema = {"type": "object", "anyOf": [{"required": ["a"]}, {"properties": {"b": {"const": 1}}}]}
    monkeypatch.setattr(schemas, "_validator", lambda _contract: Draft202012Validator(schema))
    found = schemas.omissions("any", {"b": 2})
    assert found.fields == [] and len(found.defects) == 1


def test_omissions_do_not_depend_on_the_wording_of_messages(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A reworded message leaves the omitted fields of every scaffolded record unchanged."""
    values = {"name": "pooling-study", "venue": "venue.invented-journal"}
    before = [item.missing for item in scaffold("review", values)]
    monkeypatch.setattr(schemas, "_message", lambda _error: "reworded")
    assert [item.missing for item in scaffold("review", values)] == before


BY_ID = {document["$id"]: document for document in DOCUMENTS.values()}
BY_ID[ADDRESSING_ID] = addressing_schema()


def _target(ref: str, base: str) -> tuple[str, str]:
    """Return the schema identifier and the pointer that a reference names."""
    where, _, pointer = ref.partition("#")
    return where or base, pointer


def _nodes(node: Any, pointer: str = "") -> Iterator[tuple[str, Any]]:
    """Yield each mapping of a schema with its pointer."""
    if isinstance(node, dict):
        yield pointer, node
        for key, value in node.items():
            yield from _nodes(value, f"{pointer}/{key}")
    elif isinstance(node, list):
        for rank, value in enumerate(node):
            yield from _nodes(value, f"{pointer}/{rank}")


def _reaches_titled_definition(node: Any, base: str) -> bool:
    """Return whether the references from a node reach a definition with a title."""
    while isinstance(node, dict) and "$ref" in node:
        base, pointer = _target(node["$ref"], base)
        node = BY_ID[base]
        for part in filter(None, pointer.split("/")):
            node = node[part]
        if "title" in node:
            return True
    return False


def _referenced_for_a_label() -> set[tuple[str, str]]:
    """Return each field that another field without a title references for its definition."""
    return {
        _target(node["$ref"], document["$id"])
        for document in DOCUMENTS.values()
        for _, node in _nodes(document)
        if "#/properties/" in node.get("$ref", "") and "title" not in node
    }


@pytest.mark.parametrize("name", _latest_documents())
def test_the_latest_major_gives_a_title_only_where_the_key_label_differs(name: str) -> None:
    """A title equal to the label built from its key is kept only in the two cases of the rule."""
    document = DOCUMENTS[name]
    referenced = _referenced_for_a_label()
    repeated = [
        f"{pointer}/properties/{key}"
        for pointer, node in _nodes(document)
        for key, field in (node.get("properties") or {}).items()
        if isinstance(field, dict)
        and field.get("title") == re.sub(r"[_-]+", " ", key).strip()
        and not _reaches_titled_definition(field, document["$id"])
        and (document["$id"], f"{pointer}/properties/{key}") not in referenced
    ]
    assert repeated == []
