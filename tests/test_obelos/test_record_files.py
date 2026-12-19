"""Tests of the reading of records from files and folders."""

from pathlib import Path

import pytest

from obelos.record_files import read_records

SOURCE = "_schema: obelos:source@1\nid: {}\n"


def test_a_folder_gives_its_records_in_the_order_of_the_files(tmp_path: Path) -> None:
    (tmp_path / "sub").mkdir()
    (tmp_path / ".hidden").mkdir()
    (tmp_path / "b.yml").write_text(SOURCE.format("source.b") + "---\n" + SOURCE.format("source.c"))
    (tmp_path / "a.yaml").write_text(SOURCE.format("source.a"))
    (tmp_path / "sub" / "d.yml").write_text(SOURCE.format("source.d"))
    (tmp_path / ".hidden" / "e.yml").write_text(SOURCE.format("source.e"))
    (tmp_path / "notes.md").write_text(SOURCE.format("source.f"))
    found = read_records([tmp_path, tmp_path / "a.yaml"])
    assert [r["id"] for r in found.records] == ["source.a", "source.b", "source.c", "source.d"]
    assert found.places["source.c"] == [tmp_path / "b.yml"]


@pytest.mark.parametrize("text", ["", "- a list", "key: value", "_schema: gnomon:model@1\nid: m"])
def test_a_document_of_another_tool_is_left_out(tmp_path: Path, text: str) -> None:
    (tmp_path / "other.yml").write_text(text)
    found = read_records([tmp_path])
    assert not found.records and not found.defects


@pytest.mark.parametrize(
    "text, message",
    [
        ("_schema: [obelos", "line"),
        (SOURCE.format("source.a") + "title: First\ntitle: Second\n", "title is written twice"),
        ("_schema: obelos:source@1\n", "no identifier"),
        ("_schema: obelos:source@1\nid: 3\n", "no identifier"),
    ],
)
def test_an_unreadable_record_is_a_defect(tmp_path: Path, text: str, message: str) -> None:
    (tmp_path / "record.yml").write_text(text)
    (defect,) = read_records([tmp_path]).defects
    assert defect.rule == "file"
    assert defect.record == str(tmp_path / "record.yml")
    assert message in defect.text


def test_a_file_in_another_encoding_is_a_defect(tmp_path: Path) -> None:
    (tmp_path / "record.yml").write_bytes("title: é".encode("latin-1"))
    assert [defect.rule for defect in read_records([tmp_path]).defects] == ["file"]


def test_a_date_stays_text(tmp_path: Path) -> None:
    (tmp_path / "record.yml").write_text(SOURCE.format("source.a") + "date: 2026-11-03\n")
    assert read_records([tmp_path]).records[0]["date"] == "2026-11-03"
