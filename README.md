# Obelos

![Maintenance](https://img.shields.io/maintenance/yes/2026)
[![Last Commit](https://img.shields.io/github/last-commit/esther-poniatowski/obelos)](https://github.com/esther-poniatowski/obelos/commits/main)
[![Python](https://img.shields.io/badge/python-%E2%89%A53.12-blue)](https://www.python.org/)
[![License: GPL](https://img.shields.io/badge/License-GPL--3.0-yellow.svg)](https://opensource.org/licenses/GPL-3.0)

Records the evaluation of scholarly works, from located findings to a decision.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Quick Start](#quick-start)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Acknowledgments](#acknowledgments)
- [License](#license)

## Overview

Obelos serves researchers who evaluate the work of other authors. The two main uses are the peer review of a submission and the assessment of published studies. Both evaluations follow the same course: the researcher reads a work under stated criteria, records findings on precise passages, and reaches a decision.

The tool is named after the *obelos*, the sign by which the Homeric scholars of Alexandria marked a doubtful passage. Favorable findings can also be recorded in Obelos.

> [!NOTE]
> The records of an evaluation and of a peer review are defined by the [record model](docs/internals/record-model.md) and by the [record schemas](src/obelos/data/schemas/). These records can be validated with the command `obelos check`.

### Motivation

Reading notes and review reports usually state a judgment without the passage, the criterion or the evidence behind it. The judgment then cannot be checked against the work, compared with another reading, or followed through a revised version.

### Advantages

- **Traceable judgments:** each finding names its target, such as a passage, its criterion and its evidence.
- **Explicit coverage:** each evaluation can state the parts checked and the parts left unchecked.
- **One model for two uses:** peer review and literature assessment share their findings and their criteria.
- **Optional depth:** an evaluation can cite passages alone, or the argument of the authors recorded in Logismos.

---

## Features

- [X] **Diagnostics:** display the version of the package and the platform.
- [X] **Evaluation records:** describe the source, the synopsis, the approach, the nomenclature, the criteria, the mandate and the appraisal with its findings.
- [X] **Peer review:** describe the venue, the assignment, the rounds, the requested changes and the answers sent.
- [X] **New records:** write the linked records of a new peer review or of a new venue, and list the required fields that remain to fill.
- [X] **Validation:** report the defects of the records of an evaluation, and the severity of each finding.
- [X] **Report documents:** write one resolved record per document of the report of a round, for a template to typeset.
- [ ] **Literature assessment:** record searches, screening decisions and comparisons across studies.

The order and the acceptance criteria of the planned features are stated in the [task list](TODO.md).

---

## Quick Start

After the [installation](docs/guide/installation.md), the [review of an invented manuscript](examples/pooling-of-correlated-noise/README.md) can be validated with the following command, which also displays its outcome and its open findings:

```sh
obelos check examples/pooling-of-correlated-noise
```

The displayed report is explained in the [usage guide](docs/guide/usage.md).

---

## Documentation

| Guide | Content |
| ----- | ------- |
| [Installation](docs/guide/installation.md) | Setup from a local checkout |
| [Usage](docs/guide/usage.md) | Operations available in the current version |
| [Peer review](docs/guide/peer-review/index.md) | Method of a review, from the invitation to the submitted report |
| [CLI Reference](docs/guide/cli-reference.md) | Commands and options |
| [Configuration](docs/guide/configuration.md) | Settings of the package and of the development tools |
| [Record model](docs/internals/record-model.md) | Records of an evaluation, with a short example |
| [Review of an invented manuscript](examples/pooling-of-correlated-noise/README.md) | Complete records of one evaluation |
| [Three published studies](examples/published-studies/README.md) | Approach and nomenclature of a theoretical, a computational and an experimental study |
| [Architecture](docs/internals/architecture.md) | Modules and boundaries with other tools |

---

## Contributing

The development setup and the commit format are described in the [contribution guide](CONTRIBUTING.md).

---

## Acknowledgments

### Authors

**Author**: @esther-poniatowski

For academic use, citations in various formats can be generated with the GitHub "Cite this repository" feature. The [citation metadata](CITATION.cff) file is also available.

### Third-Party Dependencies

- **[Typer](https://typer.tiangolo.com/)** -- Command-line interface.
- **[jsonschema](https://python-jsonschema.readthedocs.io/)** and **[referencing](https://referencing.readthedocs.io/)** -- Validation of the records.
- **[PyYAML](https://pyyaml.org/)** -- Reading of the records.
- **[Anagraphe](https://github.com/esther-poniatowski/anagraphe)** -- Definitions of the addresses between records.
- **[Metaplasmos](https://github.com/esther-poniatowski/metaplasmos)** (optional) -- Conversion of the report documents through the default template.
- **[Logismos](https://github.com/esther-poniatowski/logismos)** (optional, installed by the file `environment.yml` alone) -- Support report for a premise or a step rejected in a finding.

---

## License

This project is licensed under the terms of the [GNU General Public License v3.0](LICENSE).
