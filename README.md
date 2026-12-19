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

The tool is named after the *obelos*, the sign by which the Homeric scholars of Alexandria marked a doubtful passage. The records of Obelos also hold favourable findings.

> [!NOTE]
> The repository holds the [record model](docs/internals/record-model.md) and the first four [record schemas](src/obelos/data/schemas/). The package provides a diagnostics command, and no command validates a record yet.

### Motivation

Reading notes and review reports usually state a judgment without the passage, the criterion or the evidence behind it. The judgment then cannot be checked against the work, compared with another reading, or followed through a revised version.

### Advantages

- **Traceable judgments:** each finding names a passage, a criterion and its evidence.
- **Explicit coverage:** each evaluation states the parts checked and the parts left unchecked.
- **One model for two uses:** peer review and literature assessment share their findings, criteria and verdicts.
- **Optional depth:** an evaluation can cite passages alone, or a full reconstruction of the argument of the authors.

---

## Features

- [X] **Diagnostics:** display the version of the package and the platform.
- [ ] **Evaluation records:** describe the source, the mandate, the appraisal and its findings.
- [ ] **Peer review:** record the venue, the rounds, the requested changes and the report.
- [ ] **Reconstruction:** link the claims and the inference steps of an argument to passages of the source.
- [ ] **Literature assessment:** record searches, screening decisions and comparisons across studies.

The [task list](TODO.md) states the order and the acceptance criteria of the planned features.

---

## Quick Start

After the [installation](docs/guide/installation.md), the diagnostics command confirms that the package runs:

```sh
obelos info
```

The same diagnostics are available from Python:

```python
import obelos

print(obelos.info())
```

---

## Documentation

| Guide | Content |
| ----- | ------- |
| [Installation](docs/guide/installation.md) | Setup from a local checkout |
| [Usage](docs/guide/usage.md) | Operations available in the current version |
| [CLI Reference](docs/guide/cli-reference.md) | Commands and options |
| [Configuration](docs/guide/configuration.md) | Settings of the package and of the development tools |
| [Record model](docs/internals/record-model.md) | Records of an evaluation, with a short example |
| [Review of an invented manuscript](examples/pooling-of-correlated-noise/README.md) | Complete records of one evaluation |
| [Architecture](docs/internals/architecture.md) | Modules and boundaries with other tools |

---

## Contributing

The [contribution guide](CONTRIBUTING.md) describes the development setup and the commit format.

---

## Acknowledgments

### Authors

**Author**: @esther-poniatowski

For academic use, the GitHub "Cite this repository" feature generates citations in various formats. The [citation metadata](CITATION.cff) file is also available.

### Third-Party Dependencies

- **[Typer](https://typer.tiangolo.com/)** -- Command-line interface.

---

## License

This project is licensed under the terms of the [GNU General Public License v3.0](LICENSE).
