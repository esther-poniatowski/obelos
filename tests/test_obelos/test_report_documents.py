"""Tests of the resolved documents of a report, and of the command that writes them."""

from copy import deepcopy
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from obelos.cli import app
from obelos.peer_review.report_document import (
    UnresolvedValue,
    dump,
    report_documents,
    UnnamedPassage,
    shipped_patterns,
)
from obelos.record_graph import RecordGraph
from obelos.records import Defect, Record

from .record_files import load_situation
from .schema_validation import errors

ROUND = "round.pooling.second"
runner = CliRunner()


def _documents(situation: dict[str, Record]) -> list[Record]:
    graph = RecordGraph(situation.values())
    return report_documents(graph, situation[ROUND], [], shipped_patterns()).documents


def _section(document: Record, name: str) -> Record:
    return next(section for section in document["sections"] if section["id"] == name)


def _findings(section: Record) -> list[Record]:
    return [finding for group in section["groups"] for finding in group["findings"]]


@pytest.fixture(name="situation")
def fixture_situation() -> dict[str, Record]:
    return deepcopy(load_situation("journal"))


def test_each_uploaded_document_is_valid(situation: dict[str, Record]) -> None:
    documents = _documents(situation)
    assert [document["document"] for document in documents] == ["assessment"]
    assert not errors("report-document", documents[0])
    assert not errors("report-document", yaml.safe_load(dump(documents[0])))


def test_report_resolves_each_claim_in_a_finding(situation: dict[str, Record]) -> None:
    document = _documents(situation)[0]
    point = _findings(_section(document, "remaining-issues"))[0]["point"]
    appraisal = situation[point["id"]]
    finding = next(f for f in appraisal["findings"] if f["id"] == point["unit"])
    addresses = [{"id": "claims.review", "unit": unit} for unit in ("first", "second")]
    situation["claims.review"] = {
        "_schema": "logismos:claims@1",
        "id": "claims.review",
        "claims": [{"id": a["unit"], "statement": a["unit"]} for a in addresses],
    }
    finding["target"] = {"claims": [{"claim": a} for a in addresses]}
    document = _documents(situation)[0]
    target = _findings(_section(document, "remaining-issues"))[0]["target"]
    assert [claim["address"] for claim in target["claims"]] == addresses
    assert not errors("report-document", document)


def test_round_without_documents_gives_none(situation: dict[str, Record]) -> None:
    graph = RecordGraph(situation.values())
    first = situation["round.pooling.first"]
    assert not report_documents(graph, first, [], shipped_patterns()).documents


def test_readers_are_those_of_the_uploading_field(situation: dict[str, Record]) -> None:
    assert _documents(situation)[0]["readers"] == ["authors", "editors"]


def test_references_follow_the_order_of_appearance(situation: dict[str, Record]) -> None:
    document = _documents(situation)[0]
    issues = _findings(_section(document, "remaining-issues"))
    assert [(f["point"]["unit"], f["reference"]) for f in issues] == [
        ("earlier-results-on-pooling", "m1"),
        ("abstract-keeps-the-general-claim", "m2"),
    ]
    cited = [f for e in _section(document, "overview")["entries"] for f in e["findings"]]
    assert [f.get("reference") for f in cited] == [None, "m2", "m1"]


def test_titles_are_those_of_the_appraisals(situation: dict[str, Record]) -> None:
    issues = _findings(_section(_documents(situation)[0], "remaining-issues"))
    stated = {
        (record["id"], finding["id"]): finding["title"]
        for record in situation.values()
        for finding in record.get("findings", [])
    }
    assert [f["title"] for f in issues] == [
        stated[(f["point"]["id"], f["point"]["unit"])] for f in issues
    ]
    assert len(set(f["title"] for f in issues)) == 2


def _number_groups(situation: dict[str, Record]) -> Record:
    """Return the section of remaining issues of the second round, numbered by groups."""
    section = situation[ROUND]["documents"][0]["sections"][1]
    section["numbering"] = "groups"
    return section


def test_numbered_groups_carry_the_references(situation: dict[str, Record]) -> None:
    _number_groups(situation)
    document = _documents(situation)[0]
    assert not errors("report-document", document)
    groups = _section(document, "remaining-issues")["groups"]
    assert [(g["reference"], g["severity"]) for g in groups] == [("m1", "minor"), ("m2", "minor")]
    assert not any("reference" in f for g in groups for f in g["findings"])
    cited = [f for e in _section(document, "overview")["entries"] for f in e["findings"]]
    assert [f.get("reference") for f in cited] == [None, "m2", "m1"]


def test_numbered_group_takes_the_highest_severity(situation: dict[str, Record]) -> None:
    section = _number_groups(situation)
    section["severities"] = ["major", "minor"]
    section["themes"][0]["findings"] += section["themes"].pop(1)["findings"]
    next(c for c in situation[ROUND]["changes"] if c["id"] == "correct-abstract")[
        "role"
    ] = "blocking"
    document = _documents(situation)[0]
    assert not errors("report-document", document)
    group = _section(document, "remaining-issues")["groups"][0]
    assert (group["reference"], group["severity"]) == ("M1", "major")
    assert [f["severity"] for f in group["findings"]] == ["minor", "major"]
    cited = [f for e in _section(document, "overview")["entries"] for f in e["findings"]]
    assert [f.get("reference") for f in cited] == [None, "M1", "M1"]


def test_overview_entry_keeps_its_title(situation: dict[str, Record]) -> None:
    situation["appraisal.pooling.revised"]["overview"][0]["title"] = "Restricted claim"
    document = _documents(situation)[0]
    assert not errors("report-document", document)
    entries = _section(document, "overview")["entries"]
    assert [e.get("title") for e in entries] == ["Restricted claim", None]


def test_citations_print_the_references(situation: dict[str, Record]) -> None:
    entry = situation["appraisal.pooling.revised"]["overview"][0]
    entry["statement"] = "The abstract keeps the claim ([](#abstract-keeps-the-general-claim))."
    situation[ROUND]["changes"][0][
        "change"
    ] = "Correct the abstract, as for [](appraisal.pooling-of-correlated-noise#earlier-results-on-pooling)."
    document = _documents(situation)[0]
    assert not errors("report-document", document)
    resolved = _section(document, "overview")["entries"][0]
    assert resolved["statement"] == "The abstract keeps the claim (m2)."
    assert [f.get("cited_inline") for f in resolved["findings"]] == [None, True]
    abstract = _findings(_section(document, "remaining-issues"))[1]
    assert abstract["changes"][0]["change"] == "Correct the abstract, as for m1."


def test_consequence_without_statement_keeps_its_weakened_claims(
    situation: dict[str, Record],
) -> None:
    for record in situation.values():
        for finding in record.get("findings", []):
            finding.get("consequence", {}).pop("statement", None)
    document = _documents(situation)[0]
    assert not errors("report-document", document)
    consequences = [f.get("consequence") for f in _findings(_section(document, "remaining-issues"))]
    assert all(c is None or "statement" not in c for c in consequences)


def test_theme_text_change_title_and_locations_pass_through(situation: dict[str, Record]) -> None:
    round_ = situation[ROUND]
    section = next(
        s for d in round_["documents"] for s in d["sections"] if s["id"] == "remaining-issues"
    )
    section["locations"] = "omitted"
    section["themes"][0][
        "text"
    ] = "Both issues concern the abstract ([](#abstract-keeps-the-general-claim))."
    round_["changes"][0]["title"] = "Abstract"
    assert not errors("round", round_)
    document = _documents(situation)[0]
    assert not errors("report-document", document)
    resolved = _section(document, "remaining-issues")
    assert resolved["locations"] == "omitted"
    assert resolved["groups"][0]["text"].startswith("Both issues concern the abstract (")
    assert "[](#" not in resolved["groups"][0]["text"]
    changes = [c for f in _findings(resolved) for c in f["changes"]]
    assert {c.get("title") for c in changes if c["id"] == round_["changes"][0]["id"]} == {
        "Abstract"
    }


def test_cited_work_prints_its_citation_inline(situation: dict[str, Record]) -> None:
    finding = next(
        f
        for f in situation["appraisal.pooling.revised"]["findings"]
        if f["id"] == "abstract-keeps-the-general-claim"
    )
    reason = finding["reasons"][0]
    reason["evidence"].append(
        {"work": {"id": "invented-2020", "citation": "invented2020", "location": "Theorem 1"}}
    )
    reason["reasoning"] = "As [](#work:invented-2020) shows, the bound is general."
    document = _documents(situation)[0]
    assert not errors("report-document", document)
    resolved = next(
        f
        for f in _findings(_section(document, "remaining-issues"))
        if f["point"]["unit"] == "abstract-keeps-the-general-claim"
    )["reasons"][0]
    assert resolved["reasoning"] == "As invented2020, Theorem 1 shows, the bound is general."
    assert resolved["evidence"][-1] == {
        "work": {"id": "invented-2020", "citation": "invented2020", "location": "Theorem 1"},
        "cited_inline": True,
    }


def test_locations_outside_a_section_of_points_are_rejected(situation: dict[str, Record]) -> None:
    round_ = situation[ROUND]
    overview = next(
        s for d in round_["documents"] for s in d["sections"] if s["content"] == "overview"
    )
    overview["locations"] = "omitted"
    assert errors("round", round_)


def test_citation_of_a_finding_without_reference_is_reported(
    situation: dict[str, Record],
) -> None:
    entry = situation["appraisal.pooling.revised"]["overview"][0]
    entry["statement"] = "The claim holds ([](#claim-restricted-to-small-populations))."
    with pytest.raises(UnresolvedValue, match="presents under no reference"):
        _documents(situation)


def test_document_overrides_a_reference_pattern(situation: dict[str, Record]) -> None:
    situation[ROUND]["documents"][0]["reference_patterns"] = {"minor": "Minor issue {n}"}
    issues = _findings(_section(_documents(situation)[0], "remaining-issues"))
    assert [f["reference"] for f in issues] == ["Minor issue 1", "Minor issue 2"]


def test_passages_follow_the_source_of_each_finding(situation: dict[str, Record]) -> None:
    document = _documents(situation)[0]
    earlier = _findings(_section(document, "remaining-issues"))[0]
    # The first appraisal evaluates the submitted manuscript, whose passage has a container.
    assert earlier["target"]["passage"]["container"]["id"] == "introduction"
    change = _section(document, "suggested-literature")["changes"][0]
    # The round evaluates the revised manuscript, whose passage has none.
    assert "container" not in change["target"]["passage"]


def test_passage_title_passes_through(situation: dict[str, Record]) -> None:
    for record in situation.values():
        for passage in record.get("passages", []):
            if passage["id"] == "introduction":
                passage["title"] = "Model of *pooled* responses"
    assert not any(errors("source", r) for r in situation.values() if "passages" in r)
    document = _documents(situation)[0]
    earlier = _findings(_section(document, "remaining-issues"))[0]
    assert earlier["target"]["passage"]["container"]["title"] == "Model of *pooled* responses"
    assert not errors("report-document", document)


def test_grouping_by_concern(situation: dict[str, Record]) -> None:
    section = situation[ROUND]["documents"][0]["sections"][1]
    section["grouping"] = "concern"
    del section["themes"]
    document = _documents(situation)[0]
    assert not errors("report-document", document)
    groups = _section(document, "remaining-issues")["groups"]
    synopsis = situation["synopsis.pooling-of-correlated-noise.submitted"]
    stated = next(part for part in synopsis["contributions"] if part["id"] == "effect-of-pooling")
    claim = {
        "element": {
            "address": {"id": synopsis["id"], "unit": "effect-of-pooling"},
            "statement": stated["statement"],
        }
    }
    assert [{k: v for k, v in g.items() if k != "findings"} for g in groups] == [
        {"claim": claim},
        {"part_kind": "section"},
    ]


def test_critical_finding_carries_the_reason_against_any_change(
    situation: dict[str, Record],
) -> None:
    round_ = situation[ROUND]
    finding = {"id": "appraisal.pooling.revised", "unit": "abstract-keeps-the-general-claim"}
    round_["changes"] = [c for c in round_["changes"] if c["id"] != "correct-abstract"]
    round_["critical_flaws"] = [{"finding": finding, "argument": "No revision restores it."}]
    document = _documents(situation)[0]
    assert not errors("report-document", document)
    abstract = _findings(_section(document, "remaining-issues"))[1]
    assert abstract["severity"] == "critical"
    assert abstract["reference"] == "C1"
    assert abstract["no_change_reason"] == "No revision restores it."


SUBMITTED = "source.pooling-of-correlated-noise.submitted"
REVISED = "source.pooling-of-correlated-noise.revised"


def _untitle(situation: dict[str, Record], source: str, name: str) -> None:
    for passage in situation[source]["passages"]:
        if passage["id"] == name:
            passage.pop("title", None)
            passage.pop("source_label", None)


def _unnamed(situation: dict[str, Record]) -> list[UnnamedPassage]:
    graph = RecordGraph(situation.values())
    return report_documents(graph, situation[ROUND], [], shipped_patterns()).unnamed_passages


def test_passage_without_label_or_title_is_listed(situation: dict[str, Record]) -> None:
    before = _unnamed(situation)
    assert UnnamedPassage(SUBMITTED, "introduction") not in before
    _untitle(situation, SUBMITTED, "introduction")
    assert sorted(_unnamed(situation)) == sorted(
        [*before, UnnamedPassage(SUBMITTED, "introduction")]
    )


def test_passages_of_two_sources_with_one_identifier_are_listed_apart(
    situation: dict[str, Record],
) -> None:
    # The two versions of the manuscript each declare a passage statement-of-novelty.
    _untitle(situation, SUBMITTED, "statement-of-novelty")
    _untitle(situation, REVISED, "statement-of-novelty")
    unnamed = _unnamed(situation)
    assert UnnamedPassage(SUBMITTED, "statement-of-novelty") in unnamed
    assert UnnamedPassage(REVISED, "statement-of-novelty") in unnamed
    assert len(unnamed) == len(set(unnamed))


def test_undeclared_passage_is_reported(situation: dict[str, Record]) -> None:
    situation["appraisal.pooling.revised"]["findings"][1]["target"] = {"passage": "missing"}
    with pytest.raises(UnresolvedValue, match="declares no passage missing"):
        _documents(situation)


def test_each_document_lists_the_defects(situation: dict[str, Record]) -> None:
    graph = RecordGraph(situation.values())
    defect = Defect("report", ROUND, "the question q is neither shown nor omitted")
    document = report_documents(graph, situation[ROUND], [defect], shipped_patterns()).documents[0]
    assert document["defects"] == [{"code": "report", "message": f"{ROUND}: {defect.text}"}]


# --- Command ---


def _write(situation: dict[str, Record], folder: Path) -> Path:
    path = folder / "records.yml"
    path.write_text(yaml.safe_dump_all(situation.values(), sort_keys=False), encoding="utf-8")
    return path


def _run(situation: dict[str, Record], folder: Path) -> tuple[int, str, Path]:
    output = folder / "documents"
    arguments = ["report-documents", ROUND, str(_write(situation, folder)), "-o", str(output)]
    result = runner.invoke(app, arguments)
    return result.exit_code, result.output, output


def test_command_writes_one_file_per_document(situation: dict[str, Record], tmp_path: Path) -> None:
    code, output, folder = _run(situation, tmp_path)
    assert code == 0, output
    written = yaml.safe_load((folder / "assessment.yml").read_text(encoding="utf-8"))
    assert not errors("report-document", written)


def test_command_warns_of_a_passage_without_label_or_title(
    situation: dict[str, Record], tmp_path: Path
) -> None:
    _untitle(situation, SUBMITTED, "introduction")
    code, output, _ = _run(situation, tmp_path)
    assert code == 0, output
    assert f"Warning: the passage introduction of the source {SUBMITTED} has neither" in output


def test_command_writes_and_warns_on_other_defects(
    situation: dict[str, Record], tmp_path: Path
) -> None:
    situation[ROUND]["answers"][0]["comments"][0]["changes"] = ["unknown-change"]
    code, output, folder = _run(situation, tmp_path)
    assert code == 0, output
    assert "Warning:" in output and "unknown-change" in output
    written = yaml.safe_load((folder / "assessment.yml").read_text(encoding="utf-8"))
    assert {defect["code"] for defect in written["defects"]} == {"comment"}


def test_command_stops_on_a_contradiction(situation: dict[str, Record], tmp_path: Path) -> None:
    point = {"id": "appraisal.pooling-of-correlated-noise", "unit": "earlier-results-on-pooling"}
    situation[ROUND]["omitted"] = [{"point": point, "reason": "Out of scope."}]
    code, output, folder = _run(situation, tmp_path)
    assert code == 1
    assert "[contradiction]" in output
    assert not folder.exists()


def test_command_stops_on_a_hidden_point(situation: dict[str, Record], tmp_path: Path) -> None:
    form = situation["venue.invented-journal"]["report_form"]
    next(f for f in form if f["id"] == "attachments")["readers"] = [{"reader": "editors"}]
    code, output, folder = _run(situation, tmp_path)
    assert code == 1
    assert "[hidden]" in output
    assert not folder.exists()


def test_command_rejects_an_unknown_round(situation: dict[str, Record], tmp_path: Path) -> None:
    arguments = [
        "report-documents",
        "round.missing",
        str(_write(situation, tmp_path)),
        "-o",
        str(tmp_path / "documents"),
    ]
    assert runner.invoke(app, arguments).exit_code == 2


def _changes(node: object) -> list[Record]:
    """Return every resolved change below a node of a resolved document."""
    if isinstance(node, dict):
        found = list(node.get("changes", [])) if isinstance(node.get("changes"), list) else []
        return found + [c for value in node.values() for c in _changes(value)]
    if isinstance(node, list):
        return [c for value in node for c in _changes(value)]
    return []


def test_repeated_change_prints_the_text_of_the_earlier_change(
    situation: dict[str, Record],
) -> None:
    change = next(c for c in situation[ROUND]["changes"] if c["id"] == "correct-novelty")
    del change["change"]
    change["repeats"] = {"id": "round.pooling.first", "unit": "compare-with-earlier-work"}
    document = _documents(situation)[0]
    printed = [c for c in _changes(document) if c.get("id") == "correct-novelty"]
    assert printed
    assert {c["change"] for c in printed} == {
        "Compare the corrected result with the analysis of 1994."
    }
    assert not errors("report-document", document)


def test_repeat_of_a_missing_change_stops_the_resolution(situation: dict[str, Record]) -> None:
    change = next(c for c in situation[ROUND]["changes"] if c["id"] == "correct-novelty")
    del change["change"]
    change["repeats"] = {"id": "round.pooling.first", "unit": "missing-change"}
    with pytest.raises(UnresolvedValue, match="repeats no stated change"):
        _documents(situation)
