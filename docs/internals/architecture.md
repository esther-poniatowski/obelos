# Architecture

## Current package

The command `obelos` and the module call `python -m obelos` both start the Typer application of the module `obelos.cli`. The command `check` reads the records, applies the rules in stages, and writes a report. The command `report-documents` applies the same stages, then writes the resolved record of each document uploaded by an answer of a round. The linked records of a new review or of a new venue are written by the command `scaffold`. The modules divide these tasks as follows:

| Module | Responsibility |
| --- | --- |
| [records](../../src/obelos/records.py) | form of a record and of a defect |
| [record_files](../../src/obelos/record_files.py) | reading of the records in files and folders |
| [schemas](../../src/obelos/schemas.py) | validation of one record against its schema, and the addresses that the schema declares |
| [record_graph](../../src/obelos/record_graph.py) | relations defined by several shared records: versions, divided files and open points |
| [shared_rules](../../src/obelos/shared_rules.py) | rules between the shared records |
| [peer_review](../../src/obelos/peer_review/) | severity of the findings, rules and report documents of a round |
| [check](../../src/obelos/check.py) | order of the stages, over the shared records and the peer-review records |
| [report](../../src/obelos/report.py) | text of the defects, the notes and the evaluations |
| [scaffold](../../src/obelos/scaffold.py) | records of a new review or venue, built from the sets declared in [data/scaffolds](../../src/obelos/data/scaffolds/) |

The shared modules never import `peer_review`. Only `check`, `report` and `cli` use both.

## Records

The [record model](record-model.md) defines the shared records of an evaluation: the source, the synopsis, the approach, the nomenclature, the criteria set, the mandate and the appraisal. The [schemas](../../src/obelos/data/schemas/) state the rules of each record alone. The modules `shared_rules` and `peer_review` state the rules between records.

## Modules

Two modules extend the shared records:

- **Peer review** adds the venue, the assignment and the round, which holds the requested changes and the answers sent.
- **Literature assessment**, planned, adds the searches, the screening decisions, the reading order and the comparison tables.

Neither module depends on the other.

## Boundaries with other tools

| Content | Owner |
| --- | --- |
| Claims, inference steps and derivations | Logismos, in preparation |
| Questions of an inquiry, the design of its own studies, and the assessment of its answers | [Gnomon](https://github.com/esther-poniatowski/gnomon) |
| Terms and symbols that the evaluator uses in their own work | [Onomasia](https://github.com/esther-poniatowski/onomasia) |
| Arrangement of an argument for an audience | [Ekthesis](https://github.com/esther-poniatowski/ekthesis) |
| Addressing of records | [Anagraphe](https://github.com/esther-poniatowski/anagraphe) |

Three fields refer to Logismos: a main claim of the synopsis and the target of a finding cite the argument of the authors, and a reason can cite a detailed argument by the evaluator. Every link is optional. Obelos depends on no record of Gnomon or Onomasia. The nomenclature gives the expression of the evaluator as a text, which can hold a link to its definition.
