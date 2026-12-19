# Architecture

## Current package

The command `obelos` and the module call `python -m obelos` both start the Typer application of the module `obelos.cli`. The application takes the diagnostics from the function `info()` of the package.

## Records

The [record model](record-model.md) defines the shared records of an evaluation: the source, the synopsis, the criteria set, the mandate and the appraisal. The [schemas](../../src/obelos/data/schemas/) state the rules of each record alone. The rules between records are implemented in the module [record_rules](../../tests/test_obelos/record_rules.py) of the tests, until a command applies them.

## Modules

Two modules extend the shared records:

- **Peer review** adds the venue, the assignment and the round, which holds the requested changes and the answers sent.
- **Literature assessment**, planned, adds the searches, the screening decisions, the reading order and the comparison tables.

Neither module depends on the other.

## Boundaries with other tools

| Content | Owner |
| --- | --- |
| Claims, inference steps and derivations | Logismos, in preparation |
| Questions of an inquiry, and the assessment of its answers | [Gnomon](https://github.com/esther-poniatowski/gnomon) |
| Arrangement of an argument for an audience | [Ekthesis](https://github.com/esther-poniatowski/ekthesis) |
| Addressing of records | [Anagraphe](https://github.com/esther-poniatowski/anagraphe) |

Three fields refer to Logismos: a main claim of the synopsis and the target of a finding cite the argument of the authors, and a reason can cite a detailed argument by the evaluator. Every link is optional. Obelos depends on no record of Gnomon.
