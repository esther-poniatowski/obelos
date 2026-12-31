"""Inline citations of findings and of cited works in the Markdown texts of the records.

A text cites a finding with an empty Markdown link whose target names the finding. The target
`#name` names a finding of the appraisal that holds or receives the text, in its main file or in one
of its part files. The target `record#name` names a finding of the appraisal file `record`, such as
an earlier appraisal. A report replaces each citation by the printed reference of the comment that
presents the finding.

A text cites another work that a reason gives as evidence with the target `#work:name`, where
`name` is the identifier of the work in the appraisal. A report replaces the citation by the
citation of the work, followed by its location when the evidence records one.

>>> citations("a pooled estimate ([](#bridge)), and ([](appraisal.first#novelty))")
[('', 'bridge'), ('appraisal.first', 'novelty')]
>>> work_citations("as [](#work:smith-2020) reads it")
[('', 'smith-2020')]
>>> substitute("see [](#bridge).", lambda record, name: "M1")
'see M1.'
>>> substitute("as [](#work:w) reads it", lambda r, n: "M1", lambda r, n: "Author (2021)")
'as Author (2021) reads it'
"""

import re
from collections.abc import Callable, Iterator
from typing import Any

from .record_graph import RecordGraph, Unit
from .records import Record

CITATION = re.compile(r"\[\]\(([^()\s#]*)#([^()\s#]+)\)")
"""An empty link whose target is a record, possibly empty, then `#` and the name of a finding."""

WORK = "work:"
"""The prefix of the name in the citation of a cited work."""


def citations(text: str) -> list[tuple[str, str]]:
    """Return the record and the name of each finding that a text cites, in their order."""
    return [
        (match.group(1), match.group(2))
        for match in CITATION.finditer(text)
        if not match.group(2).startswith(WORK)
    ]


def work_citations(text: str) -> list[tuple[str, str]]:
    """Return the record and the identifier of each cited work that a text cites, in their order."""
    return [
        (match.group(1), match.group(2).removeprefix(WORK))
        for match in CITATION.finditer(text)
        if match.group(2).startswith(WORK)
    ]


def substitute(
    text: str,
    reference: Callable[[str, str], str],
    work: Callable[[str, str], str] | None = None,
) -> str:
    """Return a text with each citation replaced by the reference of its finding or its work.

    Parameters
    ----------
    text : str
        A Markdown text.
    reference : callable
        Returns the printed text of the citation of a finding from the record and the name that it
        gives.
    work : callable, optional
        Returns the printed text of the citation of a work from the record and the identifier that
        it gives. Without it, the citations of works stay as they are.
    """

    def replace(match: re.Match[str]) -> str:
        record, name = match.group(1), match.group(2)
        if name.startswith(WORK):
            return match.group(0) if work is None else work(record, name.removeprefix(WORK))
        return reference(record, name)

    return CITATION.sub(replace, text)


def texts(node: Any) -> Iterator[str]:
    """Yield each string held by a record, at any depth."""
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for value in node.values():
            yield from texts(node=value)
    elif isinstance(node, list):
        for value in node:
            yield from texts(node=value)


def cited_work(graph: RecordGraph, appraisal: Record, record: str, name: str) -> Record | str:
    """Return the work that a citation names, or the reason for which it names none.

    The work is the value of a `work` evidence whose identifier is `name`, in a reason of a finding
    of the appraisal, in its main file or in one of its part files.

    Parameters
    ----------
    graph : RecordGraph
        The records read.
    appraisal : Record
        The main file of the appraisal that holds or receives the text.
    record, name : str
        The record and the identifier that the citation gives. The record must be empty.
    """
    if record:
        return f"the citation {record}#{WORK}{name} names a work outside the appraisal of the text"
    works = [
        item["work"]
        for file in graph.files(appraisal)
        for finding in file.get("findings", [])
        for reason in finding.get("reasons", [])
        for item in reason.get("evidence", [])
        if "work" in item and item["work"].get("id") == name
    ]
    if len(works) != 1:
        found = "no work" if not works else "several works"
        return f"the citation #{WORK}{name} names {found} in the appraisal {appraisal["id"]}"
    return works[0]


def cited_finding(graph: RecordGraph, appraisal: Record, record: str, name: str) -> Unit | str:
    """Return the finding that a citation names, or the reason for which it names none.

    Parameters
    ----------
    graph : RecordGraph
        The records read.
    appraisal : Record
        The main file of the appraisal that holds or receives the text, for a target `#name`.
    record, name : str
        The record and the name that the citation gives. The record is empty for `#name`.
    """
    if record:
        file = graph.records.get(record)
        if file is None or not any(f["id"] == name for f in file.get("findings", [])):
            return f"the citation {record}#{name} names no finding of a record read"
        return Unit(record, name)
    holders = [
        file["id"]
        for file in graph.files(appraisal)
        if any(f["id"] == name for f in file.get("findings", []))
    ]
    if len(holders) != 1:
        found = "no finding" if not holders else f"a finding of each of {", ".join(holders)}"
        return f"the citation #{name} names {found} in the appraisal {appraisal["id"]}"
    return Unit(holders[0], name)
