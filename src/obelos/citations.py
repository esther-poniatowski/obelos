"""Inline citations of findings in the Markdown texts of the records.

A text cites a finding with an empty Markdown link whose target names the finding. The target
`#name` names a finding of the appraisal that holds or receives the text, in its main file or in one
of its part files. The target `record#name` names a finding of the appraisal file `record`, such as
an earlier appraisal. A report replaces each citation by the printed reference of the comment that
presents the finding.

>>> citations("a second-order self ([](#bridge)), and ([](appraisal.first#novelty))")
[('', 'bridge'), ('appraisal.first', 'novelty')]
>>> substitute("see [](#bridge).", lambda record, name: "M1")
'see M1.'
"""

import re
from collections.abc import Callable, Iterator
from typing import Any

from .record_graph import RecordGraph, Unit
from .records import Record

CITATION = re.compile(r"\[\]\(([^()\s#]*)#([^()\s#]+)\)")
"""An empty link whose target is a record, possibly empty, then `#` and the name of a finding."""


def citations(text: str) -> list[tuple[str, str]]:
    """Return the record and the name of each finding that a text cites, in their order."""
    return [(match.group(1), match.group(2)) for match in CITATION.finditer(text)]


def substitute(text: str, reference: Callable[[str, str], str]) -> str:
    """Return a text with each citation replaced by the reference of its finding.

    Parameters
    ----------
    text : str
        A Markdown text.
    reference : callable
        Returns the printed text of a citation from the record and the name that it gives.
    """
    return CITATION.sub(lambda match: reference(match.group(1), match.group(2)), text)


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
