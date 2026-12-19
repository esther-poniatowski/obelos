# Architecture

## Current package

The command `obelos` and the module call `python -m obelos` both start the Typer application of the module `obelos.cli`. The application takes the diagnostics from the function `info()` of the package.

## Records

The [record model](record-model.md) defines the shared records of an evaluation: the source, the criteria set, the mandate, the reconstruction and the appraisal.

## Planned modules

Two modules extend the shared records:

- **Peer review** adds the terms of the venue, the competing interests, the severity of a finding, the requested changes, the rounds, the responses of the authors to the findings, and the report.
- **Literature assessment** adds the searches, the screening decisions, the reading order and the comparison tables.

Neither module depends on the other.

## Boundaries with other tools

| Content | Owner |
| --- | --- |
| Claims, inference steps and derivations | Logismos, in preparation |
| Questions of an inquiry, and the assessment of its answers | [Gnomon](https://github.com/esther-poniatowski/gnomon) |
| Arrangement of an argument for an audience | [Ekthesis](https://github.com/esther-poniatowski/ekthesis) |
| Addressing of records | [Anagraphe](https://github.com/esther-poniatowski/anagraphe) |

Two fields refer to Logismos: the reconstruction links the argument of the authors, and a reason can link a detailed argument by the evaluator. Both links are optional. Obelos depends on no record of Gnomon.
