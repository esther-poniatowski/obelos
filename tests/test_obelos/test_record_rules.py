"""Tests of the rules between records: complete situations, and one planted defect per case."""

from collections.abc import Callable
from copy import deepcopy
from pathlib import Path
from typing import Any

import pytest
import yaml

from obelos.check import RULES, check
from obelos.peer_review.severity import severities as round_severities
from obelos.record_graph import RecordGraph
from obelos.records import Record
from obelos.schemas import admits, links
from obelos.support_links import finding_context, support_links

from .record_files import RECORDS, load_situation

Situation = dict[str, Record]
Edit = Callable[[Situation], object]

EXPECTED: dict[str, dict[str, str]] = yaml.safe_load(
    (RECORDS / "expected-severity.yml").read_text(encoding="utf-8")
)
SITUATIONS = {
    path.stem: load_situation(path.stem)
    for path in sorted(RECORDS.glob("*.yml"))
    if path.stem != "expected-severity"
}


def severities(situation: Situation) -> dict[str, dict[str, str]]:
    """Return the severity of each open finding, by round."""
    graph = RecordGraph(situation.values())
    return {
        round_["id"]: {unit.name: value for unit, value in round_severities(graph, round_).items()}
        for round_ in graph.of("round")
    }


@pytest.mark.parametrize("name", SITUATIONS)
def test_situation_satisfies_every_rule(name: str) -> None:
    assert not check(SITUATIONS[name].values()).defects


def test_graph_and_detail_targets_distinguish_the_reasoning_from_its_premises() -> None:
    situation = deepcopy(SITUATIONS["resubmitted-proof"])
    proof = situation["derivation.invented-proof"]
    proof["_schema"] = "logismos:derivation-detail@1"
    proof["argument"] = {"id": "argument.proof"}
    proof["moves"][0].pop("inputs")
    proof["moves"][0].pop("outputs")
    proof["consequences"][0].pop("from")
    proof["posits"] = [{"id": "uniform", "statement": "Convergence is uniform."}]
    premise = {"id": proof["id"], "unit": "uniform"}
    graph = {
        "_schema": "logismos:argument-graph@1",
        "id": "argument.proof",
        "claims": [{"id": "claim", "kind": "proposition", "statement": "The series converges."}],
        "reasonings": [
            {
                "id": "exchange-of-limits",
                "relation": "supports",
                "presentation": "formal",
                "premises": [{"premise": premise, "role": "assumption", "origin": "supplied"}],
                "conclusion": {"id": proof["id"], "unit": "limit"},
            },
            {
                "id": "convergence",
                "relation": "supports",
                "premises": [{"premise": {"id": proof["id"], "unit": "limit"}}],
                "conclusion": {"id": proof["id"], "unit": "convergence"},
            },
            {
                "id": "bridge",
                "relation": "supports",
                "presentation": "prose",
                "premises": [{"premise": {"id": proof["id"], "unit": "convergence"}}],
                "conclusion": "claim",
            },
        ],
    }
    situation[graph["id"]] = graph
    appraisal = situation["appraisal.proof"]
    finding = appraisal["findings"][0]
    assert not check(situation.values()).defects
    finding["target"]["element"] = premise
    assert not check(situation.values()).defects
    finding["target"]["element"] = {"id": graph["id"], "unit": "exchange-of-limits"}
    finding["target"]["premise"] = premise
    finding["reasons"][0]["argument"] = {"id": graph["id"]}
    weakened = finding["consequence"]["weakened"][0]["element"]
    weakened.update(id=graph["id"], unit="claim")
    assert not check(situation.values()).defects
    finding["target"]["premise"] = {"id": proof["id"], "unit": "limit"}
    assert any("not a premise" in d.text for d in check(situation.values()).defects)
    finding["target"].pop("premise")
    weakened["unit"] = "bridge"
    assert any("not a claim" in d.text for d in check(situation.values()).defects)
    weakened["unit"] = "claim"
    situation["synopsis.proof"] = {
        "_schema": "obelos:synopsis@1",
        "id": "synopsis.proof",
        "source": appraisal["source"],
        "main_claims": [{"id": "convergence", "claim": {"id": graph["id"], "unit": "claim"}}],
    }
    assert not check(situation.values()).defects
    situation["synopsis.proof"]["main_claims"][0]["claim"]["unit"] = "bridge"
    assert any("not a claim" in d.text for d in check(situation.values()).defects)


@pytest.mark.parametrize("contract", ["argument", "argument-graph"])
def test_claim_criteria_follow_the_recorded_support(contract: str) -> None:
    situation = deepcopy(SITUATIONS["resubmitted-proof"])
    criterion = situation["criteria.proof"]["criteria"][0]
    criterion["object"]["support_types"] = ["numerical"]
    appraisal = situation["appraisal.proof"]
    finding = appraisal["findings"][0]
    address = {"id": "argument.study", "unit": "result"}
    finding["target"]["element"] = address
    claim = {"id": "result", "statement": "The estimate converges."}
    argument = {"_schema": f"logismos:{contract}@1", "id": address["id"], "claims": [claim]}
    situation[argument["id"]] = argument
    if contract == "argument":
        support = {
            "id": "basis",
            "type": "empirical",
            "inputs": [{"citation": {"source": "Table 1"}}],
        }
        claim["supports"] = [support]
        type_key = "type"
    else:
        claim["kind"] = "proposition"
        argument["claims"].append({"id": "data", "kind": "measurement", "statement": "Data."})
        support = {
            "id": "basis",
            "method": "empirical",
            "relation": "supports",
            "premises": ["data"],
            "conclusion": "result",
        }
        argument["reasonings"] = [
            support,
            {**support, "id": "test", "relation": "tests", "method": "numerical"},
        ]
        type_key = "method"

    defects = check(situation.values()).defects
    assert any(d.rule == "criterion" and "empirical" in d.text for d in defects), defects
    support[type_key] = "numerical"
    assert not check(situation.values()).defects
    criterion["object"]["support_types"] = ["empirical"]
    assert any(d.rule == "criterion" for d in check(situation.values()).defects)
    support[type_key] = "empirical"
    assert not check(situation.values()).defects
    del support[type_key]
    assert not check(situation.values()).defects

    support[type_key] = "empirical"
    other = {**support, "id": "simulation", type_key: "numerical"}
    if contract == "argument":
        claim["supports"].append(other)
    else:
        other["conclusion"] = address
        argument["reasonings"].append(other)
    criterion["object"]["support_types"] = ["numerical"]
    assert not check(situation.values()).defects
    finding["target"]["element"] = {"id": argument["id"], "unit": "basis"}
    assert any(d.rule == "criterion" for d in check(situation.values()).defects)
    finding["target"]["element"]["unit"] = "simulation"
    assert not check(situation.values()).defects
    del finding["target"]["element"]
    assert not check(situation.values()).defects


def split_review() -> Situation:
    """Return a review with a measured premise and a conclusion in a separate claim set."""
    situation = deepcopy(SITUATIONS["resubmitted-proof"])
    appraisal = situation["appraisal.proof"]
    appraisal["_schema"] = "obelos:appraisal@2"
    round_ = situation["round.proof"]
    round_["_schema"] = "obelos:round@2"
    claims = {
        "_schema": "logismos:claims@1",
        "id": "claims.proof",
        "cases": {"id": "cases.proof"},
        "claims": [
            {
                "id": "data",
                "kind": "measurement",
                "statement": "The errors decrease.",
                "quantity": "Ratio of successive errors",
                "value": 0.5,
                "unit": "dimensionless",
            },
            {"id": "result", "kind": "proposition", "statement": "The estimate converges."},
        ],
    }
    address = {"id": claims["id"], "unit": "result"}
    appraisal["findings"][0]["target"] = {"element": address.copy()}
    appraisal["findings"][0]["consequence"]["weakened"] = [{"element": address.copy()}]
    graph = {
        "_schema": "logismos:argument-graph@3",
        "id": "argument.proof",
        "claim_set": {"id": claims["id"]},
        "reasonings": [
            {
                "id": "estimate",
                "relation": "supports",
                "method": "empirical",
                "premises": [{"premise": {"id": claims["id"], "unit": "data"}}],
                "conclusion": address,
            }
        ],
    }
    situation[claims["id"]] = claims
    situation[graph["id"]] = graph
    situation["cases.proof"] = {
        "_schema": "logismos:case-definitions@1",
        "id": "cases.proof",
        "variables": [],
        "objects": [],
        "conditions": [],
    }
    return situation


@pytest.fixture
def impact_repository(tmp_path: Path) -> Path:
    """Provide the Logismos schemas and the Anagraphe configuration for a review."""
    from anagraphe_read import ADDRESSING_ID, addressing_schema

    logismos = pytest.importorskip("logismos")
    schemas = Path(logismos.__file__).parent / "schemas"
    if not schemas.exists():
        schemas = schemas.parents[2] / "schemas"
    registry = {
        "_schema": "kleisis:schema-registry@2",
        "exports": [],
        "schemas": {},
        "resources": {ADDRESSING_ID: "addressing.yml"},
    }
    for name in (
        "argument-graph.v3.schema.yml",
        "claims.v1.schema.yml",
        "case-definitions.v1.schema.yml",
    ):
        path = schemas / name
        schema = yaml.safe_load(path.read_text())
        contract = schema["properties"]["_schema"]["const"]
        registry["schemas"][contract] = path.name
        (tmp_path / path.name).write_bytes(path.read_bytes())
    (tmp_path / "addressing.yml").write_text(yaml.safe_dump(addressing_schema()))
    (tmp_path / "registry.yml").write_text(yaml.safe_dump(registry))
    (tmp_path / "anagraphe.yml").write_text(
        yaml.safe_dump(
            {
                "_schema": "anagraphe:configuration@4",
                "repository": {"id": "test"},
                "targets": {"records": {"registry": "registry.yml"}},
            }
        )
    )
    return tmp_path


def test_finding_impact_is_independent_of_recorded_consequences(impact_repository: Path) -> None:
    """The reviewer can disagree with the graph and edit either judgment independently."""
    situation = deepcopy(SITUATIONS["support-impact"])
    app = situation["appraisal.proof"]
    finding = app["findings"][0]
    original = deepcopy(finding["consequence"])
    file = impact_repository / "appraisal.proof.yml"
    for record in situation.values():
        path = impact_repository / f"{record['id']}.yml"
        path.write_text(yaml.safe_dump(record), encoding="utf-8")
    saved = file.read_bytes()

    def report() -> list[Record]:
        before = deepcopy(app)
        items = finding_context(app, file=str(file))
        assert app == before
        assert file.read_bytes() == saved
        assert not [item for item in items if "severity" in item], items
        assert not check(situation.values()).defects
        assert severities(situation) == {"round.impact-proof": {"unjustified-exchange": "major"}}
        return [item for item in items if item["label"].startswith("If ")]

    # The saved appraisal names both claims, but the exchange supports convergence alone.
    assert [row["element"]["unit"] for row in original["weakened"]] == [
        "convergence",
        "error-bound",
    ]
    initial = report()
    assert [row["value"] for row in initial] == ["Blocked · convergence · exchange-limits"]

    # The open form takes precedence over the saved appraisal.
    finding["rejected"]["unit"] = "direct-bound"
    changed = report()
    assert changed == [
        {
            "kind": "context",
            "path": "findings[0].rejected",
            "label": "If direct-bound is rejected",
            "value": "Blocked · error-bound · direct-bound",
            "target": {"id": "argument.proof", "unit": "direct-bound"},
        }
    ]
    assert finding["consequence"] == original

    # Keep the disagreement when editing both the wording and the list.
    finding["consequence"] = {
        "statement": "Only convergence loses support.",
        "weakened": [{"element": {"id": "claims.proof", "unit": "convergence"}}],
    }
    assert report() == changed


def test_finding_impact_reports_surviving_supports(impact_repository: Path) -> None:
    """A failed reasoning blocks a combination while its other input retains support."""
    tmp_path = impact_repository
    situation = split_review()
    app = situation["appraisal.proof"]
    finding = app["findings"][0]
    finding["target"] = {"claims": [{"claim": finding["target"]["element"]}]}
    graph = situation["argument.proof"]
    claims = situation["claims.proof"]
    for unit in ("other", "joint", "alternative", "parallel"):
        claims["claims"].append({"id": unit, "kind": "proposition", "statement": unit})
    for name, conclusion, premises in (
        ("independent", "other", ["data"]),
        ("combine", "joint", ["result", "other"]),
        ("dependent", "alternative", ["result"]),
        ("separate", "alternative", ["data"]),
        ("pair", "parallel", ["other", "data"]),
    ):
        graph["reasonings"].append(
            {
                "id": name,
                "relation": "supports",
                "method": "analytical",
                "premises": [{"premise": {"id": claims["id"], "unit": unit}} for unit in premises],
                "conclusion": {"id": claims["id"], "unit": conclusion},
                **({"use": "combine"} if name in {"combine", "pair"} else {}),
            }
        )
    round_ = situation["round.proof"]
    round_["documents"] = [{"sections": [{"argument": {"id": graph["id"]}}]}]
    for record in (round_, graph, claims, situation["cases.proof"]):
        (tmp_path / f"{record['id']}.yml").write_text(yaml.safe_dump(record))
    file = str(tmp_path / "appraisal.yml")

    def report() -> list[Record]:
        items = finding_context(app, file=file)
        assert not [item for item in items if "severity" in item], items
        return [item for item in items if item["label"].startswith("If ")]

    assert not report()
    finding["rejected"] = {"id": graph["id"], "unit": "estimate"}
    rows = report()
    assert [row["value"] for row in rows] == [
        "Blocked · result · estimate",
        "Blocked · joint · combine",
        "Blocked · alternative · dependent",
        "Still available · alternative · separate",
        "Still available · other · independent",
        "Still available · parallel · pair",
    ]
    assert all(row["path"] == "findings[0].rejected" for row in rows)
    assert all(
        row["target"] == {"id": graph["id"], "unit": row["value"].split(" · ")[-1]} for row in rows
    )
    finding["target"]["claims"].append({"claim": {"id": claims["id"], "unit": "other"}})
    finding["rejected"] = {"id": claims["id"], "unit": "result"}
    rows = report()
    assert all(row["label"] == "If result is rejected" for row in rows)
    assert {row["value"] for row in rows} == {
        "Blocked · joint · combine",
        "Blocked · alternative · dependent",
        "Still available · alternative · separate",
        "Still available · other · independent",
        "Still available · parallel · pair",
    }
    del finding["rejected"]
    assert not report()
    finding["rejected"] = {"id": graph["id"], "unit": "estimate"}
    finding["criterion_status"] = "undecided"
    assert not report()
    assert any(d.rule == "schema" for d in check(situation.values()).defects)


def test_claim_list_tracks_each_support_after_removal(tmp_path: Path) -> None:
    situation = split_review()
    app = situation["appraisal.proof"]
    graph = situation["argument.proof"]
    round_ = situation["round.proof"]
    round_["documents"] = [{"sections": [{"argument": {"id": graph["id"]}}]}]
    graph["reasonings"].append(
        {
            "id": "observation",
            "relation": "supports",
            "method": "empirical",
            "conclusion": {"id": "claims.proof", "unit": "data"},
        }
    )
    target = app["findings"][0]["target"] = {
        "claims": [{"claim": {"id": "claims.proof", "unit": "result"}}]
    }
    for record in (round_, graph, situation["claims.proof"]):
        (tmp_path / f"{record['id']}.yml").write_text(yaml.safe_dump(record))

    def links_by_row() -> dict[str, str]:
        contexts = finding_context(app, file=str(tmp_path / "appraisal.yml"))
        return {item["path"]: item["target"]["unit"] for item in contexts if "target" in item}

    first = "findings[0].target.claims[0].claim"
    second = "findings[0].target.claims[1].claim"
    assert links_by_row() == {first: "estimate"}
    target["claims"].append({"claim": {"id": "claims.proof", "unit": "data"}})
    assert links_by_row() == {first: "estimate", second: "observation"}
    target["claims"].pop(0)
    assert links_by_row() == {first: "observation"}


def test_claim_list_requires_distinct_claims_and_checks_each_address() -> None:
    situation = split_review()
    finding = situation["appraisal.proof"]["findings"][0]
    row = {"claim": finding["target"]["element"]}
    finding["target"] = {"claims": [row]}
    assert not check(situation.values()).defects
    finding["target"]["claims"].append(deepcopy(row))
    assert any(d.rule == "schema" for d in check(situation.values()).defects)
    finding["target"]["claims"][1]["claim"]["unit"] = "missing"
    assert any(d.rule == "reference" for d in check(situation.values()).defects)
    finding["target"]["claims"].clear()
    assert any(d.rule == "schema" for d in check(situation.values()).defects)


def test_finding_on_separate_claim_uses_only_its_positive_support() -> None:
    situation = split_review()
    criterion = situation["criteria.proof"]["criteria"][0]["object"]
    criterion["support_types"] = ["empirical"]
    assert not check(situation.values()).defects
    edges = situation["argument.proof"]["reasonings"]
    edges.append({**edges[0], "id": "check", "relation": "tests", "method": "numerical"})
    other = deepcopy(situation["argument.proof"])
    other.update(id="argument.other", claim_set={"id": "claims.other"})
    other["reasonings"][0].update(
        method="numerical", conclusion={"id": "claims.other", "unit": "result"}
    )
    other["reasonings"][0]["premises"][0]["premise"]["id"] = "claims.other"
    situation["claims.other"] = {**situation["claims.proof"], "id": "claims.other"}
    situation[other["id"]] = other
    criterion["support_types"] = ["numerical"]
    defects = check(situation.values()).defects
    assert any(d.rule == "criterion" and "empirical" in d.text for d in defects), defects
    edges.append({**edges[0], "id": "simulation", "method": "numerical"})
    assert not check(situation.values()).defects


def test_split_claim_address_requires_a_declared_claim() -> None:
    situation = split_review()
    element = situation["appraisal.proof"]["findings"][0]["target"]["element"]
    element["unit"] = "estimate"
    defects = check(situation.values()).defects
    assert any(d.rule == "reference" and "estimate" in d.text for d in defects)
    element.update(id="argument.proof", unit="estimate")
    assert not check(situation.values()).defects
    element.update(id="claims.proof", unit="result")
    situation["appraisal.proof"]["_schema"] = "obelos:appraisal@1"
    situation["round.proof"]["_schema"] = "obelos:round@1"
    assert any(d.rule == "reference" for d in check(situation.values()).defects)


def test_round_selects_the_graph_and_preserves_the_premise_address() -> None:
    situation = split_review()
    appraisal = situation["appraisal.proof"]
    finding = appraisal["findings"][0]
    graph = situation["argument.proof"]
    other = deepcopy(graph)
    other["id"] = "argument.other"
    other["reasonings"][0]["method"] = "numerical"
    situation[other["id"]] = other
    situation["round.proof"]["documents"] = [
        {
            "id": "reconstruction",
            "title": "Reconstruction",
            "sections": [
                {
                    "id": "proof",
                    "title": "Proof",
                    "content": "argument",
                    "argument": {"id": graph["id"]},
                }
            ],
        }
    ]
    situation["venue.mathematics"]["report_form"][0]["files"] = True
    situation["round.proof"]["answers"][0]["files"] = [
        {"location": "proof.pdf", "document": "reconstruction"}
    ]
    result = check(situation.values())
    assert not result.defects
    assert result.graph is not None
    assert list(result.graph.supporting_reasonings(finding["target"]["element"], appraisal)) == [
        (graph, graph["reasonings"][0])
    ]
    for rejected in (
        {"id": graph["id"], "unit": "estimate"},
        {"id": "claims.proof", "unit": "data"},
    ):
        finding["rejected"] = rejected
        assert not check(situation.values()).defects
    for rejected in (
        {"id": other["id"], "unit": "estimate"},
        {"id": "claims.proof", "unit": "result"},
    ):
        finding["rejected"] = rejected
        assert any(d.rule == "type" for d in check(situation.values()).defects)
    finding["rejected"] = {"id": graph["id"], "unit": "estimate"}
    finding["criterion_status"] = "met"
    assert any(d.rule == "schema" for d in check(situation.values()).defects)
    finding["criterion_status"] = "not-met"
    del finding["rejected"]
    finding["target"] = {
        "element": {"id": graph["id"], "unit": "estimate"},
        "premise": {"id": "claims.proof", "unit": "data"},
    }
    assert not check(situation.values()).defects
    finding["target"]["premise"]["unit"] = "result"
    assert any("not a premise" in d.text for d in check(situation.values()).defects)


def test_finding_scope_follows_the_round_before_a_claim_is_chosen(tmp_path: Path) -> None:
    situation = split_review()
    app = situation["appraisal.proof"]
    app["findings"][0]["target"] = {"element": {}}
    graph = situation["argument.proof"]
    other = deepcopy(graph)
    other.update(id="argument.other", claim_set={"id": "claims.other"})
    round_ = situation["round.proof"]
    section = {"argument": {"id": graph["id"]}}
    round_["documents"] = [{"sections": [section]}]
    for data in (graph, other, app, round_):
        (tmp_path / f"{data['id']}.yml").write_text(yaml.safe_dump(data))
    for selected in (graph, other):
        section["argument"]["id"] = selected["id"]
        (tmp_path / "round.proof.yml").write_text(yaml.safe_dump(round_))
        items = finding_context(app, file=str(tmp_path / "appraisal.proof.yml"))
        assert items[0]["path"] == "findings[0].target.element"
        assert items[0]["choice_scope"] == {
            "contracts": ["logismos:claims@1"],
            "records": [selected["claim_set"]["id"]],
        }
        assert items[1]["choice_scope"] == {
            "contracts": ["logismos:argument-graph", "logismos:argument"],
            "records": [selected["id"]],
        }


def test_support_links_follow_the_round_and_the_open_finding(tmp_path: Path) -> None:
    situation = split_review()
    appraisal = situation["appraisal.proof"]
    graph = situation["argument.proof"]
    alternate = deepcopy(graph)
    alternate["id"] = "argument.other"
    alternate["reasonings"][0].update(id="simulation", method="numerical")
    graph["reasonings"].append(
        {
            **graph["reasonings"][0],
            "id": "test",
            "relation": "tests",
        }
    )
    round_ = situation["round.proof"]
    section = {"argument": {"id": graph["id"]}}
    round_["documents"] = [{"sections": [section]}]
    for record in (graph, alternate, situation["claims.proof"], appraisal):
        (tmp_path / f"{record['id']}.yml").write_text(yaml.safe_dump(record))
    file = str(tmp_path / "appraisal.proof.yml")
    assert support_links(appraisal, file=file) == []
    for selected, reasoning in [(graph, "estimate"), (alternate, "simulation")]:
        section["argument"]["id"] = selected["id"]
        (tmp_path / "round.yml").write_text(yaml.safe_dump(round_))
        links = support_links(appraisal, file=file)
        assert [link["target"] for link in links] == [{"id": selected["id"], "unit": reasoning}]
        assert links[0]["path"] == "findings[0].target.element"
    appraisal["findings"][0]["target"]["element"]["unit"] = "data"
    assert support_links(appraisal, file=file) == []


def test_part_links_use_the_selected_graph_or_report_its_absence(tmp_path: Path) -> None:
    situation = split_review()
    main = situation["appraisal.proof"]
    part = {
        "_schema": "obelos:appraisal@2",
        "id": "appraisal.part",
        "part_of": {"id": main["id"]},
        "findings": main.pop("findings"),
    }
    graph = situation["argument.proof"]
    other = deepcopy(graph)
    other["id"] = "argument.other"
    other["reasonings"][0]["id"] = "other-proof"
    round_ = situation["round.proof"]
    section = {"argument": {"id": graph["id"]}}
    round_["documents"] = [{"sections": [section]}]
    (tmp_path / "parts").mkdir()
    (tmp_path / "graphs").mkdir()
    file = tmp_path / "parts" / "finding.yml"
    file.write_text(yaml.safe_dump(part))
    for record in (main, situation["claims.proof"]):
        (tmp_path / f"{record['id']}.yml").write_text(yaml.safe_dump(record))
    for record in (graph, other):
        (tmp_path / "graphs" / f"{record['id']}.yml").write_text(yaml.safe_dump(record))
    for selected, reasoning in [(graph, "estimate"), (other, "other-proof")]:
        section["argument"]["id"] = selected["id"]
        (tmp_path / "round.yml").write_text(yaml.safe_dump(round_))
        links = support_links(part, file=str(file), review_root=tmp_path)
        assert [link["target"] for link in links] == [{"id": selected["id"], "unit": reasoning}]
        assert support_links(part, file=str(file), review_root=tmp_path.name) == links
    with pytest.raises(ValueError, match="outside the review collection"):
        support_links(part, file=str(file), review_root="unrelated")
    section["argument"]["id"] = "argument.missing"
    (tmp_path / "round.yml").write_text(yaml.safe_dump(round_))
    issues = support_links(part, file=str(file), review_root=tmp_path)
    assert len(issues) == 1
    assert issues[0]["severity"] == "error" and "argument.missing" in issues[0]["message"]
    assert issues[0]["path"] == "findings[0].target.element"
    assert "target" not in issues[0]


def test_only_a_criterion_on_earlier_work_requires_another_work() -> None:
    situation = deepcopy(SITUATIONS["journal"])
    _finding(situation, FIRST, "earlier-results-on-pooling")["reasons"].pop()
    criterion = _item(situation["criteria.theory-with-simulations"]["criteria"], "new-main-result")
    del criterion["cites_prior_work"]
    assert not any(d.rule == "prior-work" for d in check(situation.values()).defects)


def test_partly_met_result_cites_a_met_and_an_unmet_finding() -> None:
    situation = deepcopy(SITUATIONS["journal"])
    result = _result(situation, SECOND, "correct-claims")
    result.update(criterion_status="partly-met")
    result["findings"].append("claim-restricted-to-small-populations")
    assert not [d for d in check(situation.values()).defects if d.rule == "result"]


def test_sections_present_strengths_and_questions_to_the_authors() -> None:
    situation = deepcopy(SITUATIONS["journal"])
    for comment in _comments(situation, FIRST_ROUND):
        comment.pop("questions", None)
    defects = check(situation.values()).defects
    assert any(d.rule == "report" and "definition-of-table-uncertainty" in d.text for d in defects)
    sections = [
        {"id": "strengths", "title": "Strengths", "content": "strengths"},
        {"id": "questions", "title": "Questions", "content": "questions"},
    ]
    document = {"id": "assessment", "title": "Assessment", "sections": sections}
    situation[FIRST_ROUND]["documents"] = [document]
    upload = {"location": "assessment.pdf", "document": "assessment"}
    situation[FIRST_ROUND]["answers"].append({"field": "attachments", "files": [upload]})
    assert not check(situation.values()).defects


def test_severities_are_the_expected_ones() -> None:
    found = {key: value for s in SITUATIONS.values() for key, value in severities(s).items()}
    assert found == EXPECTED


def test_expected_severities_cover_every_value() -> None:
    values = {value for findings in EXPECTED.values() for value in findings.values()}
    assert values == {"critical", "major", "minor", "none"}


def test_inherited_parts_keep_the_synopsis_that_states_them() -> None:
    graph = RecordGraph(SITUATIONS["journal"].values())
    revised = graph.records["source.pooling-of-correlated-noise.revised"]
    parts = {name: part.record for name, part in graph.statement(revised, "synopsis").items()}
    assert parts["effect-of-pooling"] == "synopsis.pooling-of-correlated-noise.submitted"
    assert parts["variance-decreases-in-small-populations"] == "synopsis.pooling.revised"
    assert "variance-decreases-without-limit" not in parts


def test_notes_name_the_doubtful_points() -> None:
    found = {
        name: [note.text for note in check(situation.values()).notes]
        for name, situation in SITUATIONS.items()
    }
    assert {name for name, messages in found.items() if messages} == {
        "data-set",
        "journal",
        "theorem",
    }
    assert found["journal"] == 2 * [
        "earlier-results-on-pooling removes a support, but is only minor"
    ]
    assert found["data-set"] == [
        "half-of-traces-clipped is major, but affects no claim",
        "no-error-bars-in-replicate-panel removes a support, but is only minor",
        "protocol-cannot-be-followed is major, but affects no claim",
    ]
    assert "wrong-sign-in-second-term affects only claims dropped" in found["theorem"][0]


# --- Planted defects ------------------------------------------------------------------------------

FIRST = "appraisal.pooling-of-correlated-noise"
SECOND = "appraisal.pooling.revised"
APPROACH = "approach.pooling-of-correlated-noise.submitted"
FIRST_ROUND = "round.pooling.first"
SECOND_ROUND = "round.pooling.second"
DATA = "appraisal.data-set"
DATA_ROUND = "round.data-set"


def _item(items: list[Any], name: str) -> Any:
    return next(item for item in items if item["id"] == name)


def _finding(situation: Situation, appraisal: str, name: str) -> Any:
    return _item(situation[appraisal]["findings"], name)


def _entry(situation: Situation, appraisal: str, name: str) -> Any:
    """Return the follow-up entry of a finding or of a question."""
    return next(
        entry
        for entry in situation[appraisal]["follow_up"]
        if entry.get("point", {}).get("unit") == name
    )


def _remove_entry(situation: Situation, appraisal: str, name: str) -> None:
    situation[appraisal]["follow_up"].remove(_entry(situation, appraisal, name))


def _result(situation: Situation, appraisal: str, criterion: str) -> Any:
    return next(r for r in situation[appraisal]["criterion_results"] if r["criterion"] == criterion)


def _comments(situation: Situation, round_: str) -> Any:
    return next(a["comments"] for a in situation[round_]["answers"] if "comments" in a)


def _answer(situation: Situation, round_: str, field: str) -> Any:
    return next(a for a in situation[round_]["answers"] if a["field"] == field)


def _section(situation: Situation, name: str) -> Any:
    document = _item(situation[SECOND_ROUND]["documents"], "assessment")
    return _item(document["sections"], name)


def _add_copy(situation: Situation, original: str, name: str, **fields: Any) -> None:
    situation[name] = {**deepcopy(situation[original]), "id": name, **fields}


def _lose_the_first_round(s: Situation) -> None:
    del s[SECOND]["previous"], s[SECOND]["follow_up"]


def _forget_a_concern(s: Situation) -> None:
    _add_copy(s, DATA, "appraisal.data-set.later", previous={"id": DATA})
    for section in ("findings", "questions", "concerns"):
        del s["appraisal.data-set.later"][section]


def _link_an_earlier_review(s: Situation) -> None:
    _add_copy(s, "appraisal.grant", "appraisal.grant.earlier", findings=[], criterion_results=[])
    s["appraisal.grant"]["previous"] = {"id": "appraisal.grant.earlier"}


def _name_hidden_authors(s: Situation, transparency: str = "double-anonymized") -> None:
    s["venue.invented-journal"]["identity_transparency"] = transparency
    s["source.pooling-of-correlated-noise.revised"]["authors"] = ["Invented Author"]


def _request_a_change_from_applicants(s: Situation) -> None:
    finding = {"id": "appraisal.grant", "unit": "no-test-of-second-objective"}
    change = {"id": "add-test", "change": "Add a test.", "role": "blocking", "findings": [finding]}
    s["round.grant"]["changes"] = [change]
    _comments(s, "round.grant")[0]["changes"] = ["add-test"]


def _drop_an_undecided_finding(s: Situation) -> None:
    del s["round.conference.first"]["changes"]
    _comments(s, "round.conference.first")[0].pop("changes")


def _drop_a_defect_of_the_part_file(s: Situation) -> None:
    s[DATA_ROUND]["changes"].remove(_item(s[DATA_ROUND]["changes"], "complete-protocol"))
    _item(_comments(s, DATA_ROUND), "protocol").pop("changes")


def _hide_a_criticism(s: Situation) -> None:
    comment = _comments(s, FIRST_ROUND).pop(0)
    _answer(s, FIRST_ROUND, "comments-to-editor")["comments"].append(comment)


def _show_a_defect_without_change(s: Situation) -> None:
    address = _item(s[FIRST_ROUND]["changes"], "restrict-claim")["findings"].pop()
    _comments(s, FIRST_ROUND)[0]["findings"] = [address]


BOUND = {"id": FIRST, "unit": "lower-bound-on-variance"}


def _cite_a_question_as_a_finding(s: Situation) -> None:
    comment = _item(_comments(s, FIRST_ROUND), "uncertainty-and-code")
    comment["findings"] = comment.pop("questions")


def _cite_a_finding_as_a_question(s: Situation) -> None:
    _comments(s, FIRST_ROUND)[0]["questions"] = [BOUND]


def _link_a_question_to_a_result(s: Situation) -> None:
    address = {"id": FIRST, "unit": "definition-of-table-uncertainty"}
    _result(s, SECOND, "new-main-result")["linked_findings"].append(address)


def _revise_the_approach(s: Situation) -> None:
    """Drop the model on which the methods of the first version still rely."""
    s["approach.pooling.revised"] = {
        "_schema": "obelos:approach@2",
        "id": "approach.pooling.revised",
        "source": {"id": "source.pooling-of-correlated-noise.revised"},
        "dropped": ["uniform-noise-correlation"],
    }


def _usable_signals(situation: Situation) -> Record:
    """Return the result of the criterion with a threshold in the data-set situation."""
    results = situation["appraisal.data-set"]["criterion_results"]
    return next(result for result in results if result["criterion"] == "usable-signals")


def _repeat(situation: Situation, address: Record) -> None:
    """Make the change on novelty of the second journal round repeat the change at an address."""
    change = _item(situation["round.pooling.second"]["changes"], "correct-novelty")
    del change["change"]
    change["repeats"] = address


# Each defect names the situation, the edit that plants it, and the rule that reports it.
DEFECTS: dict[str, tuple[str, Edit, str]] = {
    "consequence-without-list": (
        "journal",
        lambda s: _finding(s, FIRST, "lower-bound-on-variance")["consequence"].pop("affected"),
        "schema",
    ),
    "criterion-selected-twice": (
        "theorem",
        lambda s: s["mandate.theorem"]["criteria"].append(s["mandate.theorem"]["criteria"][0]),
        "unique",
    ),
    "findings-with-one-name": (
        "journal",
        lambda s: s[FIRST]["findings"].append(s[FIRST]["findings"][0]),
        "unique",
    ),
    "question-named-as-a-finding": (
        "data-set",
        lambda s: s[DATA]["questions"].append(
            {**s[DATA]["questions"][0], "id": "wrong-date-in-caption"}
        ),
        "unique",
    ),
    "unknown-step": (
        "resubmitted-proof",
        lambda s: s["appraisal.proof"]["findings"][0]["target"]["element"].update(unit="missing"),
        "reference",
    ),
    "address-of-a-record-of-another-type": (
        "journal",
        lambda s: s[SECOND]["mandate"].update(id="source.pooling-of-correlated-noise"),
        "reference",
    ),
    "unknown-record-type": (
        "journal",
        lambda s: s[SECOND].update(_schema="obelos:apraisal@1"),
        "schema",
    ),
    "question-cited-as-a-finding": ("journal", _cite_a_question_as_a_finding, "type"),
    "finding-cited-as-a-question": ("journal", _cite_a_finding_as_a_question, "type"),
    "question-linked-to-a-result": ("journal", _link_a_question_to_a_result, "type"),
    "concern-as-a-critical-flaw": (
        "data-set",
        lambda s: s[DATA_ROUND].update(
            critical_flaws=[
                {"finding": {"id": DATA, "unit": "drift-of-electrodes"}, "argument": "None exists."}
            ]
        ),
        "type",
    ),
    "change-that-removes-a-question": (
        "journal",
        lambda s: s[FIRST_ROUND]["changes"][0]["findings"].append(
            {"id": FIRST, "unit": "definition-of-table-uncertainty"}
        ),
        "type",
    ),
    "versions-in-a-circle": (
        "theorem",
        lambda s: s["source.theorem.first"].update(previous={"id": "source.theorem.second"}),
        "version",
    ),
    "round-on-a-part-file": (
        "data-set",
        lambda s: s[DATA_ROUND]["appraisal"].update(id="appraisal.data-set.methods"),
        "main-file",
    ),
    "part-of-a-part-file": (
        "data-set",
        lambda s: _add_copy(
            s, f"{DATA}.methods", f"{DATA}.other", part_of={"id": f"{DATA}.methods"}
        ),
        "main-file",
    ),
    "finding-that-depends-on-an-answered-question": (
        "journal",
        lambda s: _item(s[FIRST]["questions"], "definition-of-table-uncertainty").update(
            status="answered",
            answer="The standard deviation.",
            evidence=[{"passage": "variance-by-population-size"}],
        ),
        "question",
    ),
    "unknown-minimum-grade": (
        "journal",
        lambda s: s["mandate.pooling-of-correlated-noise"]["criteria"][-1].update(
            threshold="superb"
        ),
        "criterion",
    ),
    "unknown-passage": (
        "journal",
        lambda s: _finding(s, SECOND, "abstract-keeps-the-general-claim")["target"].update(
            passage="unlimited-precision"
        ),
        "passage",
    ),
    "previous-appraisal-of-another-work": (
        "theorem",
        lambda s: s["source.theorem.second"].pop("previous"),
        "version",
    ),
    "dropped-part-never-stated": (
        "journal",
        lambda s: s["synopsis.pooling.revised"]["dropped"].append("missing"),
        "version",
    ),
    "two-synopses-of-one-version": (
        "theorem",
        lambda s: _add_copy(s, "synopsis.theorem.first", "synopsis.theorem.other"),
        "version",
    ),
    "two-approaches-of-one-version": (
        "journal",
        lambda s: _add_copy(s, APPROACH, "approach.pooling.other"),
        "version",
    ),
    "unknown-passage-of-an-approach": (
        "journal",
        lambda s: s[APPROACH]["models"][0].update(passage="missing"),
        "passage",
    ),
    "components-of-two-lists-with-one-name": (
        "journal",
        lambda s: s[APPROACH]["models"][0].update(id="simulation-of-the-variance"),
        "unique",
    ),
    "unknown-component": (
        "journal",
        lambda s: s[APPROACH]["methods"][0].update(uses=["missing"]),
        "component",
    ),
    "component-that-uses-itself": (
        "journal",
        lambda s: s[APPROACH]["models"][0].update(uses=["uniform-noise-correlation"]),
        "component",
    ),
    "assumption-used-as-a-component": (
        "journal",
        lambda s: s[APPROACH]["methods"][1].update(uses=["negligible-covariances"]),
        "component",
    ),
    "dropped-component-still-used": ("journal", _revise_the_approach, "component"),
    "unknown-finding-of-a-result": (
        "journal",
        lambda s: s[SECOND]["criterion_results"][0].update(findings=["missing"]),
        "finding",
    ),
    "criterion-outside-the-mandate": (
        "journal",
        lambda s: s[SECOND]["findings"][0].update(criterion="missing"),
        "criterion",
    ),
    "unknown-grade": (
        "conference",
        lambda s: s["appraisal.conference.first"]["criterion_results"][0].update(grade="superb"),
        "criterion",
    ),
    "undeclared-passage-of-a-follow-up": (
        "journal",
        lambda s: s[SECOND]["follow_up"][0].update(passage="missing-passage"),
        "passage",
    ),
    "met-below-the-threshold": (
        "data-set",
        lambda s: _usable_signals(s).update(criterion_status="met", reason="The traces suffice."),
        "result",
    ),
    "not-met-at-the-threshold": (
        "data-set",
        lambda s: _usable_signals(s).update(grade="good", criterion_status="not-met"),
        "result",
    ),
    "repeat-of-its-own-round": (
        "journal",
        lambda s: _repeat(s, {"id": "round.pooling.second", "unit": "correct-abstract"}),
        "rounds",
    ),
    "affected-element-of-the-approach": (
        "journal",
        lambda s: _finding(s, FIRST, "lower-bound-on-variance")["consequence"]["affected"][0][
            "element"
        ].update(id=APPROACH, unit="variance-of-the-average"),
        "affected",
    ),
    "open-defect-absent-from-its-result": (
        "journal",
        lambda s: (
            _result(s, SECOND, "new-main-result").pop("linked_findings"),
            _result(s, SECOND, "new-main-result").update(criterion_status="met", reason="New."),
        ),
        "result",
    ),
    "defect-of-a-part-file-absent-from-its-result": (
        "data-set",
        lambda s: _result(s, DATA, "accurate-text").pop("linked_findings"),
        "result",
    ),
    "result-of-a-defective-criterion-missing": (
        "journal",
        lambda s: s[SECOND]["criterion_results"].remove(_result(s, SECOND, "correct-claims")),
        "result",
    ),
    "criterion-met-against-a-defect": (
        "journal",
        lambda s: _result(s, SECOND, "correct-claims").update(criterion_status="met"),
        "result",
    ),
    "finding-without-status": (
        "journal",
        lambda s: _remove_entry(s, SECOND, "earlier-results-on-pooling"),
        "follow-up",
    ),
    "finding-lost-in-the-third-round": (
        "theorem",
        lambda s: _remove_entry(s, "appraisal.theorem.third", "wrong-sign-in-second-term"),
        "follow-up",
    ),
    "question-lost-in-the-third-round": (
        "theorem",
        lambda s: _remove_entry(s, "appraisal.theorem.third", "value-of-constant"),
        "follow-up",
    ),
    "concern-lost-in-a-later-appraisal": ("data-set", _forget_a_concern, "follow-up"),
    "partly-addressed-by-a-satisfied-criterion": (
        "journal",
        lambda s: _entry(s, SECOND, "lower-bound-on-variance").update(
            findings=["claim-restricted-to-small-populations"]
        ),
        "status",
    ),
    "addressed-by-a-defect": (
        "journal",
        lambda s: _entry(s, SECOND, "neglected-covariances-at-large-size").update(
            findings=["abstract-keeps-the-general-claim"]
        ),
        "status",
    ),
    "second-round-without-link": ("journal", _lose_the_first_round, "rounds"),
    "earlier-review-for-an-agency-that-excludes-it": ("grant", _link_an_earlier_review, "terms"),
    "change-asked-from-applicants": ("grant", _request_a_change_from_applicants, "terms"),
    "authors-named-at-an-anonymized-venue": ("journal", _name_hidden_authors, "terms"),
    "partly-met-without-a-met-finding": (
        "journal",
        lambda s: _result(s, SECOND, "correct-claims").update(criterion_status="partly-met"),
        "result",
    ),
    "novelty-denied-without-an-earlier-work": (
        "journal",
        lambda s: _finding(s, FIRST, "earlier-results-on-pooling")["reasons"].pop(),
        "prior-work",
    ),
    "unknown-option": (
        "journal",
        lambda s: s[FIRST_ROUND]["answers"][-1].update(option="Perhaps"),
        "form",
    ),
    "mandatory-field-without-answer": (
        "journal",
        lambda s: s[FIRST_ROUND]["answers"].pop(),
        "form",
    ),
    "grade-written-twice": (
        "conference",
        lambda s: s["round.conference.first"]["answers"].append(
            {"field": "soundness-score", "text": "2"}
        ),
        "form",
    ),
    "unknown-field": (
        "theorem",
        lambda s: s["round.theorem.first"]["answers"].append({"field": "missing", "text": "Yes."}),
        "form",
    ),
    "comment-on-an-unknown-change": (
        "journal",
        lambda s: _comments(s, FIRST_ROUND)[0]["changes"].append("missing"),
        "comment",
    ),
    "change-in-no-comment": (
        "journal",
        lambda s: _comments(s, FIRST_ROUND).remove(
            _item(_comments(s, FIRST_ROUND), "larger-populations")
        ),
        "report",
    ),
    "request-without-answer": (
        "journal",
        lambda s: s[FIRST_ROUND]["answers"].pop(1),
        "report",
    ),
    "question-to-the-authors-not-shown": (
        "journal",
        lambda s: _item(_comments(s, FIRST_ROUND), "uncertainty-and-code").pop("questions"),
        "report",
    ),
    "open-concern-not-mentioned": ("data-set", lambda s: s[DATA_ROUND].pop("omitted"), "report"),
    "undecided-finding-not-shown": ("conference", _drop_an_undecided_finding, "report"),
    "defect-of-a-part-file-not-shown": ("data-set", _drop_a_defect_of_the_part_file, "report"),
    "addressed-defect-in-a-change": (
        "journal",
        lambda s: s[SECOND_ROUND]["changes"][0]["findings"].append(BOUND),
        "report",
    ),
    "criticism-for-the-editor-alone": ("journal", _hide_a_criticism, "hidden"),
    "document-not-uploaded": (
        "journal",
        lambda s: s[SECOND_ROUND]["answers"].remove(_answer(s, SECOND_ROUND, "attachments")),
        "document",
    ),
    "file-of-an-unknown-document": (
        "journal",
        lambda s: _answer(s, SECOND_ROUND, "attachments")["files"][0].update(document="missing"),
        "document",
    ),
    "finding-outside-every-theme": (
        "journal",
        lambda s: _section(s, "remaining-issues")["themes"].pop(),
        "document",
    ),
    "theme-outside-the-selection": (
        "journal",
        lambda s: _section(s, "remaining-issues").update(severities=["major"]),
        "document",
    ),
    "file-in-a-field-without-files": (
        "journal",
        lambda s: _answer(s, SECOND_ROUND, "comments-to-authors").update(
            files=[{"location": "Invented file"}]
        ),
        "form",
    ),
    "addition-in-no-section": (
        "journal",
        lambda s: _item(s[SECOND_ROUND]["documents"], "assessment")["sections"].pop(),
        "report",
    ),
    "overview-of-a-dropped-claim": (
        "journal",
        lambda s: _item(s[SECOND]["overview"], "restricted-claim")["target"]["element"].update(
            id="synopsis.pooling-of-correlated-noise.submitted",
            unit="variance-decreases-without-limit",
        ),
        "overview",
    ),
    "defect-without-change": ("journal", _show_a_defect_without_change, "severity"),
    "change-and-argument-against-any-change": (
        "journal",
        lambda s: s[FIRST_ROUND].update(
            critical_flaws=[{"finding": BOUND, "argument": "None exists."}]
        ),
        "contradiction",
    ),
    "finding-shown-and-omitted": (
        "journal",
        lambda s: s[FIRST_ROUND].update(omitted=[{"point": BOUND, "reason": "Minor."}]),
        "contradiction",
    ),
    "citation-of-an-unknown-finding": (
        "journal",
        lambda s: _item(s[SECOND]["overview"], "restricted-claim").update(
            statement="The claim holds ([](#missing-finding))."
        ),
        "citation",
    ),
    "citation-of-an-unknown-work": (
        "journal",
        lambda s: _item(s[SECOND]["findings"], "abstract-keeps-the-general-claim")["reasons"][
            0
        ].update(reasoning="As [](#work:missing-work) shows."),
        "citation",
    ),
    "citation-in-a-round-of-an-unknown-record": (
        "journal",
        lambda s: s[SECOND_ROUND]["changes"][0].update(
            change="Correct the abstract ([](appraisal.missing#abstract-keeps-the-general-claim))."
        ),
        "citation",
    ),
}


@pytest.mark.parametrize("case", DEFECTS)
def test_planted_defect_is_reported(case: str) -> None:
    name, edit, rule = DEFECTS[case]
    situation = deepcopy(SITUATIONS[name])
    edit(situation)
    defects = check(situation.values()).defects
    assert rule in {defect.rule for defect in defects}, defects


def test_citations_of_existing_findings_are_accepted() -> None:
    situation = deepcopy(SITUATIONS["journal"])
    _item(situation[SECOND]["overview"], "restricted-claim")[
        "statement"
    ] = "The abstract keeps the general claim ([](#abstract-keeps-the-general-claim))."
    situation[SECOND_ROUND]["changes"][0][
        "change"
    ] = "Correct the novelty ([](appraisal.pooling-of-correlated-noise#earlier-results-on-pooling))."
    reason = _item(situation[SECOND]["findings"], "abstract-keeps-the-general-claim")["reasons"][0]
    reason["evidence"].append({"work": {"id": "invented-2020", "citation": "invented2020"}})
    reason["reasoning"] = "As [](#work:invented-2020) shows."
    assert not check(situation.values()).defects


def test_each_rule_has_a_planted_defect() -> None:
    assert {rule for _, _, rule in DEFECTS.values()} == set(RULES) - {"file"}


@pytest.mark.parametrize("name", SITUATIONS)
def test_a_link_to_another_record_never_stops_the_check(name: str) -> None:
    """Replace each target by every record that its schema admits, and by one of another type."""
    situation = SITUATIONS[name]
    for identifier, record in situation.items():
        if not record["_schema"].startswith("obelos:"):
            continue
        for rank, link in enumerate(links(record)):
            admitted = [r["id"] for r in situation.values() if admits(link.contracts, r["_schema"])]
            others = [name for name in situation if name not in admitted]
            for other in [*admitted, *others[:1]]:
                edited = deepcopy(situation)
                links(edited[identifier])[rank].address["id"] = other
                check(edited.values())


def test_later_stages_are_named_when_they_are_skipped() -> None:
    situation = deepcopy(SITUATIONS["journal"])
    situation[SECOND]["mandate"]["id"] = "mandate.missing"
    result = check(situation.values())
    assert [defect.rule for defect in result.defects] == ["reference"]
    assert result.skipped == ["the history of the records", "the relations between the records"]
    assert result.graph is None


def test_records_with_one_identifier_are_reported() -> None:
    records = list(SITUATIONS["theorem"].values())
    assert "unique" in {defect.rule for defect in check([*records, records[0]]).defects}


def _swap_roles(round_: Record, role: str, other: str) -> None:
    for change in round_.get("changes", []):
        if change.get("role") == role:
            change["role"] = other


@pytest.mark.parametrize(
    "role, other", [("blocking", "non-blocking"), ("non-blocking", "blocking")]
)
def test_severity_follows_the_role_of_a_change(role: str, other: str) -> None:
    situation = deepcopy(SITUATIONS["journal"])
    _swap_roles(situation[FIRST_ROUND], role, other)
    assert severities(situation)[FIRST_ROUND] != EXPECTED[FIRST_ROUND]


@pytest.mark.parametrize(
    "transparency, reported",
    [
        ("all-identities-visible", False),
        ("single-anonymized", False),
        ("double-anonymized", True),
        ("triple-anonymized", True),
        ("unstated", False),
    ],
)
def test_authors_are_hidden_only_at_double_and_triple_anonymized_venues(
    transparency: str, reported: bool
) -> None:
    situation = deepcopy(SITUATIONS["journal"])
    _name_hidden_authors(situation, transparency)
    texts = [defect.text for defect in check(situation.values()).defects]
    hidden = "the venue hides the authors, but the source names them"
    assert (hidden in texts) == reported, texts


def test_severity_follows_the_argument_against_any_change() -> None:
    situation = deepcopy(SITUATIONS["resubmitted-proof"])
    del situation["round.proof"]["critical_flaws"]
    assert severities(situation)["round.proof"] == {"unjustified-exchange": "none"}


def test_a_narrower_claim_leaves_the_severity_of_an_open_defect() -> None:
    found = severities(SITUATIONS["theorem"])
    assert found["round.theorem.first"] == found["round.theorem.second"]


def test_two_records_cannot_share_an_identifier() -> None:
    record = SITUATIONS["theorem"]["mandate.theorem"]
    with pytest.raises(ValueError, match="two records"):
        RecordGraph([record, record])


def test_threshold_and_status_agree() -> None:
    situation = deepcopy(SITUATIONS["data-set"])
    _usable_signals(situation).update(criterion_status="met", reason="The traces suffice.")
    texts = [d.text for d in check(situation.values()).defects if d.rule == "result"]
    assert texts == ["usable-signals is met, but its grade poor is below the threshold good"]
    _usable_signals(situation).update(grade="good")
    assert not [d for d in check(situation.values()).defects if d.rule == "result"]


def test_repeat_of_an_earlier_round_is_accepted() -> None:
    situation = deepcopy(SITUATIONS["journal"])
    _repeat(situation, {"id": "round.pooling.first", "unit": "compare-with-earlier-work"})
    assert not check(situation.values()).defects


@pytest.mark.parametrize(
    ("appraisal", "round_", "admitted"),
    [
        ("obelos:appraisal@3", "obelos:round@3", False),
        ("obelos:appraisal@4", "obelos:round@3", False),
        ("obelos:appraisal@4", "obelos:round@4", True),
        ("obelos:appraisal@5", "obelos:round@5", True),
    ],
)
def test_a_component_with_a_list_of_passages_is_cited_from_the_majors_4(
    appraisal: str, round_: str, admitted: bool
) -> None:
    """A finding targets a component of an approach of major 3 only from the majors of ADR 0009."""
    situation = deepcopy(SITUATIONS["journal"])
    situation["approach.pooling.revised"] = {
        "_schema": "obelos:approach@3",
        "id": "approach.pooling.revised",
        "source": {"id": "source.pooling-of-correlated-noise.revised"},
        "models": [
            {
                "id": "pooled-model",
                "description": "A pooled model.",
                "passage": ["restricted-claim", "abstract"],
            }
        ],
    }
    for record in situation.values():
        family = record["_schema"].split("@")[0]
        record["_schema"] = {"obelos:appraisal": appraisal, "obelos:round": round_}.get(
            family, record["_schema"]
        )
    finding = situation["appraisal.pooling.revised"]["findings"][0]
    finding["target"] = {"element": {"id": "approach.pooling.revised", "unit": "pooled-model"}}
    rules = [defect.rule for defect in check(situation.values()).defects]
    assert rules == [] if admitted else rules and set(rules) == {"reference"}


def test_passage_affected_alone_needs_a_part_of_the_synopsis() -> None:
    situation = deepcopy(SITUATIONS["journal"])
    situation["source.pooling-of-correlated-noise.revised"]["passages"].append(
        {"id": "discussion", "type": "section"}
    )
    finding = _finding(situation, SECOND, "abstract-keeps-the-general-claim")
    finding["consequence"]["affected"] = [{"passage": "discussion"}]
    notes = [note.text for note in check(situation.values()).notes if note.rule == "affected"]
    assert notes == [
        "abstract-keeps-the-general-claim affects the passage discussion, "
        "which no part of the synopsis cites"
    ]
    finding["consequence"]["affected"] = [{"passage": "restricted-claim"}]
    assert not [note for note in check(situation.values()).notes if note.rule == "affected"]
