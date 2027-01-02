"""Tests of the default templates of a report document, converted by Metaplasmos.

Only these tests depend on Metaplasmos. They are skipped when the installed Metaplasmos has no
reader of YAML records.
"""

from copy import deepcopy
from importlib.resources import files
from pathlib import Path
from typing import Any

import pytest
import yaml

pytest.importorskip("metaplasmos.conversion.records")

# pylint: disable=wrong-import-position  # imported after the check that the reader exists
from metaplasmos import convert_file  # noqa: E402
from metaplasmos.conversion.records import RecordError  # noqa: E402

CONTRACT = "obelos:report-document@3"
TEMPLATES = "data/report-document/templates"
DEFAULT = {"package": "obelos", "path": f"{TEMPLATES}/report-document.md.j2"}
FIXTURE = Path(__file__).parents[1] / "report-documents" / "invented-assessment.yml"
DOCUMENT: dict[str, Any] = yaml.safe_load(FIXTURE.read_text(encoding="utf-8"))


def _convert(
    document: dict[str, Any],
    folder: Path,
    to: str = "markdown",
    template=None,
    parameters: dict[str, Any] | None = None,
) -> str:
    path = folder / "assessment.yml"
    path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
    # Metaplasmos selects the template and its parameters by the exact contract of the record.
    contract = document["_schema"]
    records: dict[str, Any] = {"templates": {contract: template or DEFAULT}}
    if parameters is not None:
        records["parameters"] = {contract: parameters}
    return convert_file(path, config={"read": {"records": records}}, base_dir=folder, to=to)


def _section(document: dict[str, Any], name: str) -> dict[str, Any]:
    return next(section for section in document["sections"] if section["id"] == name)


def _first_finding(document: dict[str, Any], name: str) -> dict[str, Any]:
    return _section(document, name)["groups"][0]["findings"][0]


def test_each_template_declares_the_contract() -> None:
    """The document template reads parameters, so it declares @2; the imported parts read none."""
    contracts = {"report-document.md.j2": "@2", "parts.md.j2": "@1"}
    templates = [t for t in (files("obelos") / TEMPLATES).iterdir() if t.name.endswith(".j2")]
    assert sorted(t.name for t in templates) == sorted(contracts)
    for template in templates:
        text = template.read_text(encoding="utf-8")
        declaration = f"{{# metaplasmos:record-template{contracts[template.name]} #}}"
        assert text.startswith(declaration), template.name


@pytest.mark.parametrize("major", [1, 2])
def test_a_record_of_an_earlier_major_prints_as_a_record_of_the_latest_major(
    tmp_path: Path, major: int
) -> None:
    """The default template converts a record written before the latest major under its own key."""
    earlier = {**DOCUMENT, "_schema": f"obelos:report-document@{major}"}
    parameters = {"reference_form": "sentence"}
    assert _convert(earlier, tmp_path, parameters=parameters) == _convert(
        DOCUMENT, tmp_path, parameters=parameters
    )


def test_default_reference_form_is_parenthesized(tmp_path: Path) -> None:
    default = _convert(DOCUMENT, tmp_path)
    assert default == _convert(DOCUMENT, tmp_path, parameters={"reference_form": "parenthesized"})
    assert not default.startswith("\n")


def test_sentence_form_follows_the_unchanged_statement(tmp_path: Path) -> None:
    markdown = _convert(DOCUMENT, tmp_path, parameters={"reference_form": "sentence"})
    assert "but the general claim does not follow. See M1.\n" in markdown
    assert "does not follow (M1)" not in markdown


def test_sentence_form_keeps_the_ranges(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    entry = _section(document, "overview")["entries"][0]
    entry["findings"] = []
    for rank in (1, 2, 3):
        _cite(entry, f"m{rank}", "minor", rank)
    _cite(entry, "M1", "major", 1)
    markdown = _convert(document, tmp_path, parameters={"reference_form": "sentence"})
    assert "does not follow. See m1–m3, M1.\n" in markdown


def test_sentence_form_prints_nothing_without_references(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    entry = _section(document, "overview")["entries"][0]
    entry["statement"] = "The saturation holds (M1), but the general claim does not follow."
    entry["findings"][0]["cited_inline"] = True
    markdown = _convert(document, tmp_path, parameters={"reference_form": "sentence"})
    assert "but the general claim does not follow.\n" in markdown
    assert "See M1" not in markdown


def test_reference_form_outside_the_choices_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(RecordError, match="bracketed"):
        _convert(DOCUMENT, tmp_path, parameters={"reference_form": "bracketed"})


def test_open_finding_follows_the_comment_form(tmp_path: Path) -> None:
    markdown = _convert(DOCUMENT, tmp_path)
    # The title names the defect and ends with its period inside the bold, and the location
    # follows it in parentheses.
    assert (
        "**M1. General claim beyond equal correlations.** (Theorem 2 in Section 3) The proof assumes"
        in markdown
    )
    assert "See invented2020, Theorem 1. The main claim holds only for equal correlations." in (
        markdown
    )
    assert "*Requested change:* Restrict the claim to equal correlations" in markdown


def test_headings_follow_the_document(tmp_path: Path) -> None:
    markdown = _convert(DOCUMENT, tmp_path)
    assert markdown.startswith("# Assessment\n")
    assert "\n## Major issues\n" in markdown
    # A group by concern is headed by the statement of the claim that its findings weaken.
    assert "\n### Pooling saturates under correlated noise\n" in markdown


def test_overview_cites_the_references(tmp_path: Path) -> None:
    markdown = _convert(DOCUMENT, tmp_path)
    assert "but the general claim does not follow (M1)." in markdown


def _cite(entry: dict[str, Any], reference: str, severity: str, rank: int, **fields: Any) -> None:
    point = {"id": "appraisal.pooling-of-correlated-noise", "unit": f"finding-{reference}"}
    entry["findings"].append(
        {"point": point, "reference": reference, "severity": severity, "rank": rank, **fields}
    )


def test_consecutive_references_print_as_a_range(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    entry = _section(document, "overview")["entries"][0]
    entry["findings"] = []
    for rank in (1, 2, 3):
        _cite(entry, f"m{rank}", "minor", rank)
    _cite(entry, "m3", "minor", 3)
    _cite(entry, "M1", "major", 1)
    _cite(entry, "M2", "major", 2)
    markdown = _convert(document, tmp_path)
    assert "does not follow (m1–m3, M1, M2).\n" in markdown


def test_reference_cited_inline_is_not_repeated(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    entry = _section(document, "overview")["entries"][0]
    entry["statement"] = "The saturation holds (M1), but the general claim does not follow."
    entry["findings"][0]["cited_inline"] = True
    _cite(entry, "m2", "minor", 2)
    markdown = _convert(document, tmp_path)
    assert "The saturation holds (M1), but the general claim does not follow (m2).\n" in markdown


def test_strengths_print_the_reasons_for(tmp_path: Path) -> None:
    markdown = _convert(DOCUMENT, tmp_path)
    assert (
        "**Derivation of the saturation for equal correlations.** (Section 3) Each step" in markdown
    )


def test_point_on_the_whole_work_prints_no_location(tmp_path: Path) -> None:
    markdown = _convert(DOCUMENT, tmp_path)
    assert "- **Sizes of the simulated populations.** Which population sizes" in markdown
    assert "Whole work" not in markdown


def test_additions_are_marked_optional(tmp_path: Path) -> None:
    markdown = _convert(DOCUMENT, tmp_path)
    assert "- *Optional.* Show the capacity for larger populations." in markdown


def test_critical_finding_states_why_no_change_helps(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    finding = _first_finding(document, "major-issues")
    finding.update(severity="critical", reference="C1", changes=[])
    finding["no_change_reason"] = "The approach cannot reach unequal correlations."
    markdown = _convert(document, tmp_path)
    assert "*No change removes the defect:* The approach cannot reach unequal" in markdown
    assert "*Requested change:* Restrict" not in markdown


def _numbered_major_group(document: dict[str, Any]) -> dict[str, Any]:
    """Number the major group, with a second finding that cites the same change."""
    group = _section(document, "major-issues")["groups"][0]
    first = group["findings"][0]
    group.update(reference=first.pop("reference"), severity=first["severity"])
    second = deepcopy(first)
    second.update(title="Bound beyond equal off-diagonal terms")
    second["point"]["unit"] = "bound-unsupported"
    group["findings"].append(second)
    return group


def test_numbered_group_carries_the_reference_in_its_heading(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    _numbered_major_group(document)
    markdown = _convert(document, tmp_path)
    assert "\n### M1. Pooling saturates under correlated noise\n" in markdown
    assert "\n**General claim beyond equal correlations.** (Theorem 2 in Section 3) The" in markdown
    assert "**M1. General claim" not in markdown


def test_change_shared_in_a_numbered_group_prints_once(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    _numbered_major_group(document)
    markdown = _convert(document, tmp_path)
    assert markdown.count("*Requested change:* Restrict the claim") == 1
    position = markdown.index
    assert (
        position("**General claim beyond")
        < position("*Requested change:* Restrict")
        < position("**Bound beyond")
    )


def test_non_blocking_change_is_suggested_without_consequence(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    minor = _first_finding(document, "minor-issues")
    minor["consequence"] = {"statement": "The equations of Section 3 read ambiguously."}
    markdown = _convert(document, tmp_path)
    assert "*Suggested change:* Name the noise by another symbol." in markdown
    assert "*Requested change:* Name the noise" not in markdown
    assert "read ambiguously" not in markdown
    # A blocking change keeps the consequence of its finding.
    assert "The main claim holds only for equal correlations." in markdown


def test_consequence_without_statement_prints_nothing(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    for section in document["sections"]:
        for group in section.get("groups", []):
            for finding in group["findings"]:
                finding.get("consequence", {}).pop("statement", None)
    markdown = _convert(document, tmp_path)
    assert "The main claim holds only for equal correlations." not in markdown
    assert "*Requested change:* Restrict the claim" in markdown


def test_overview_entry_prints_its_title(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    entry = _section(document, "overview")["entries"][0]
    entry["title"] = "Saturation"
    entry["findings"].append(deepcopy(entry["findings"][0]))
    markdown = _convert(document, tmp_path)
    assert "**Saturation.** The saturation holds" in markdown
    assert "does not follow (M1).\n" in markdown


def test_part_after_a_block_starts_a_paragraph(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    finding = _first_finding(document, "major-issues")
    finding["reasons"][0]["reasoning"] = (
        "The proof reads:\n\n> All off-diagonal terms equal $\\rho$.\n\n"
        "Two readings remain:\n\n- equal terms only;\n- a new bound."
    )
    finding["changes"][0]["change"] = "Either:\n\n- restrict the claim;\n- prove the general case."
    markdown = _convert(document, tmp_path)
    # The parts before the block still run into the paragraph of the label.
    assert "(Theorem 2 in Section 3) The proof assumes equal correlations. The proof reads:\n" in (
        markdown
    )
    assert "\n> All off-diagonal terms equal $\\rho$.\n" in markdown
    # The evidence after the list opens a paragraph instead of continuing the last item.
    assert "- a new bound.\n\nSee invented2020, Theorem 1. The main claim holds" in markdown
    assert "*Requested change:* Either:\n\n- restrict the claim;\n- prove the general case." in (
        markdown
    )


def test_part_opening_with_a_block_starts_a_paragraph(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    finding = _first_finding(document, "major-issues")
    finding["reasons"][0]["reasoning"] = "1. the bound;\n2. the limit."
    finding["changes"][0]["change"] = "- restrict the claim;\n- prove the general case."
    markdown = _convert(document, tmp_path)
    assert "The proof assumes equal correlations.\n\n1. the bound;\n2. the limit.\n\nSee" in (
        markdown
    )
    assert "*Requested change:*\n\n- restrict the claim;" in markdown


def test_part_after_a_closing_paragraph_continues_it(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    finding = _first_finding(document, "major-issues")
    finding["reasons"][0][
        "reasoning"
    ] = "Two readings remain:\n\n- equal terms only;\n- a new bound.\n\nNeither holds."
    markdown = _convert(document, tmp_path)
    # The evidence after the closing paragraph of the reasoning continues that paragraph.
    assert "- a new bound.\n\nNeither holds. See invented2020, Theorem 1." in markdown


def test_part_after_an_indented_continuation_starts_a_paragraph(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    finding = _first_finding(document, "major-issues")
    finding["reasons"][0]["reasoning"] = "1. the bound;\n2. the limit.\n\n   The limit fails."
    markdown = _convert(document, tmp_path)
    assert "   The limit fails.\n\nSee invented2020, Theorem 1." in markdown


def test_section_without_locations_prints_the_title_alone(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    _section(document, "major-issues")["locations"] = "omitted"
    markdown = _convert(document, tmp_path)
    assert "**M1. General claim beyond equal correlations.** The proof assumes" in markdown
    # The other sections keep their locations.
    assert " (Theorem 2 in Section 3)" not in markdown.split("## Major issues")[1].split("##")[0]


def test_change_title_and_theme_text_print(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    _section(document, "literature")["changes"][0]["title"] = "Earlier bounds"
    _first_finding(document, "major-issues")["changes"][0]["title"] = "Scope of the claim"
    _section(document, "themes")["groups"][0]["text"] = "The exposition omits two steps."
    markdown = _convert(document, tmp_path)
    assert "- *Optional.* **Earlier bounds.** " in markdown
    assert "*Requested change:* **Scope of the claim.** Restrict the claim" in markdown
    heading = "### " + _section(document, "themes")["groups"][0]["theme"]
    assert heading + "\n\nThe exposition omits two steps.\n\n**" in markdown


def test_work_cited_inline_prints_no_reference(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    evidence = _first_finding(document, "major-issues")["reasons"][0]["evidence"]
    next(item for item in evidence if "work" in item)["cited_inline"] = True
    markdown = _convert(document, tmp_path)
    assert "See invented2020" not in markdown
    assert "equal off-diagonal terms. The main claim holds" in markdown


def test_group_without_change_labels_continues_the_finding(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    _section(document, "major-issues")["groups"][0]["change_labels"] = "omitted"
    markdown = _convert(document, tmp_path)
    assert "*Requested change:*" not in markdown.split("## Major issues")[1].split("\n## ")[0]
    assert "The main claim holds only for equal correlations. Restrict the claim" in markdown


def test_passage_without_source_label_prints_the_evaluator_label(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    passage = _first_finding(document, "major-issues")["target"]["passage"]
    del passage["source_label"]
    passage["title"] = "Bound on the SVD step"
    assert "(Bound on the SVD step in Section 3) The" in _convert(document, tmp_path)


def test_type_prints_in_words(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    _first_finding(document, "major-issues")["target"]["passage"]["type"] = "main-theorem"
    assert "(Main theorem 2 in Section 3) The" in _convert(document, tmp_path)


def test_passage_without_label_or_title_prints_its_identifier_in_words(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    passage = _first_finding(document, "major-issues")["target"]["passage"]
    del passage["source_label"]
    passage.pop("title", None)
    passage["id"] = "svd-step"
    assert "(Svd step in Section 3) The" in _convert(document, tmp_path)


def test_passage_title_keeps_its_hyphens_and_capitals(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    passage = _first_finding(document, "major-issues")["target"]["passage"]
    passage["title"] = "Bound of the Fano-type ratio"
    assert "(Theorem 2 in Section 3) The" in _convert(document, tmp_path)
    del passage["source_label"]
    assert "(Bound of the Fano-type ratio in Section 3) The" in _convert(document, tmp_path)


def test_source_label_reads_as_literal_text(tmp_path: Path) -> None:
    document = deepcopy(DOCUMENT)
    _first_finding(document, "major-issues")["target"]["passage"]["source_label"] = "2*a*"
    latex = _convert(document, tmp_path, to="latex")
    assert "Theorem 2*a* in Section 3" in latex
    assert "\\textit{a}" not in latex


def test_document_converts_to_latex(tmp_path: Path) -> None:
    latex = _convert(DOCUMENT, tmp_path, to="latex")
    assert latex.startswith("\\section{Assessment}")
    assert (
        "\\textbf{M1. General claim beyond equal correlations.} (Theorem 2 in Section 3) The"
        in latex
    )
    assert "$I_N$" in latex


def test_label_keeps_its_form_when_lead_ins_are_read(tmp_path: Path) -> None:
    path = tmp_path / "assessment.yml"
    path.write_text(yaml.safe_dump(DOCUMENT, sort_keys=False), encoding="utf-8")
    read = {
        "records": {"templates": {CONTRACT: DEFAULT}},
        "paragraphs": {"lead_ins": True, "lead_in_qualifiers": ["(.+)"]},
    }
    latex = convert_file(path, config={"read": read}, base_dir=tmp_path, to="latex")
    # The default lead-in template of Metaplasmos prints the same label as the template.
    assert (
        "\\textbf{M1. General claim beyond equal correlations.} (Theorem 2 in Section 3) The"
        in latex
    )


def test_template_of_the_consumer_replaces_the_default(tmp_path: Path) -> None:
    own = tmp_path / "own.md.j2"
    own.write_text(
        "{# metaplasmos:record-template@1 #}\n{{ record.title | heading(1) }}\n", encoding="utf-8"
    )
    markdown = _convert(DOCUMENT, tmp_path, template="own.md.j2")
    assert markdown.strip() == "# Assessment"
