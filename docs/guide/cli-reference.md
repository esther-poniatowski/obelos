# CLI Reference

## Global Options

```text
obelos [OPTIONS] COMMAND [ARGS]
```

| Option | Description |
| ------ | ----------- |
| `--version`, `-v` | Display the version and exit. |
| `--help` | Display the help message and exit. |

## Commands

### `check`

Validate the records of an evaluation, and display the outcome and the severity of the findings.

```text
obelos check PATHS...
```

Each path is a YAML file, or a folder whose YAML files are read at every depth. Files and folders whose names start with a dot are left out. The command reads the records of Obelos, and the records of Logismos that they cite. Each record cited must belong to one of the paths, even when its address names another repository.

| Status | Meaning |
| ------ | ------- |
| 0 | No rule is violated. The report can still hold points to read again. |
| 1 | At least one rule is violated. |
| 2 | A path does not exist, or no path holds a record. |

### `report-documents`

Write one resolved record per document of the report of a round. A template typesets each document from its record alone.

```text
obelos report-documents ROUND PATHS... --output FOLDER
```

The argument `ROUND` names the round by its identifier, and the command reads the paths as the command `check` reads them. The command writes one file for each document uploaded by an answer of the round, and names the file after the identifier of the document. Each file holds a record of the contract `obelos:report-document@2`. That record holds the findings selected by each section with their severity, the printed reference of each comment, and the labels of each passage cited. Each comment presents one open finding, or one group of findings in a section whose field `numbering` holds `groups`. The command replaces each citation of a finding in a text by the reference of the comment that presents it, and each citation of a work by the citation of that work. A document of the round can override the pattern of a printed reference under `reference_patterns`.

The command writes the files despite a violated rule. The command displays each violation as a warning, and each file lists the violations. The command also warns of each cited passage that has neither a source label nor a title. A template prints such a passage by its identifier in words. These words lack the capitals and the hyphens of compounds, and a title gives the passage its exact words. Two rules stop the command before it writes any file: no point is both shown and omitted, and no point is hidden from the authors.

The output folder must lie outside the paths given to the command `check`. A resolved record has no identifier, so `check` would report it as a defect.

| Option | Description |
| ------ | ----------- |
| `--output`, `-o` | Folder that receives the files. The command creates it and replaces a file of the same name. |

| Status | Meaning |
| ------ | ------- |
| 0 | The files are written. The output can hold warnings. |
| 1 | No file is written: a visibility rule is violated, a defect found before the rules of rounds stops the check, a selected point cites an undeclared passage or criterion, or a text cites a finding that the document presents under no reference, or a work that the appraisal does not identify. |
| 2 | A path does not exist, or the records read hold no round of that identifier. |

The converter [Metaplasmos](https://github.com/esther-poniatowski/metaplasmos) typesets a resolved record in LaTeX or in Markdown through a template. Obelos ships a default template. That template prints each open finding in the comment form of the [report drafting](peer-review/report-drafting.md) guide. The optional dependencies `templates` of Obelos install Metaplasmos. The specification file below converts the document `assessment` with the default template:

```yaml
read:
  records:
    templates:
      obelos:report-document@2:
        package: obelos
        path: data/report-document/templates/report-document.md.j2
chapters:
  - file: documents/assessment.yml
```

Metaplasmos selects a template by the exact contract of the record. A record written by an earlier Obelos holds the contract `obelos:report-document@1`. Its specification file names the same template entry and the same parameters under that key. A template of the consumer replaces the default template: the specification file names the path of that template in place of the package entry.

The parameter `reference_form` of the default template sets the form of the references after the statement of an overview entry. The value `parenthesized`, the default, prints the references between parentheses before the final period of the statement: `the claim does not follow (M1, M2).` The value `sentence` prints them in a sentence after the unchanged statement: `the claim does not follow. See M1, M2.` The specification file sets the value under the contract of the record:

```yaml
read:
  records:
    parameters:
      obelos:report-document@2: {reference_form: sentence}
```

The default template declares the template contract `metaplasmos:record-template@2`. The optional dependencies `templates` install a Metaplasmos revision that reads this contract. An older Metaplasmos stops the conversion with an error on the contract.

### `scaffold`

Write the records of a new peer review or of a new venue, linked by their identifiers.

Each record receives its identifier, its links to the other records, and its contract at the latest major of its type. The fields filled by the reviewer are left out. The records of each kind are written by one of these commands:

```text
obelos scaffold venue NAME [--output-dir FOLDER] [--force]
obelos scaffold review NAME --venue VENUE [--output-dir FOLDER] [--force]
```

A name must hold lowercase letters and digits, joined by single hyphens, such as `invented-journal`. The kind `venue` consists of two files: the venue record `NAME.yml`, of identifier `venue.NAME`, and its criteria set `NAME.criteria.yml`, of identifier `criteria.NAME`. Both files are shared by the reviews for the venue. The kind `review` consists of five records in the folder `NAME`:

| File | Identifier | Links |
| --- | --- | --- |
| `assignment.yml` | `assignment.NAME` | the venue named by `--venue` |
| `mandate.yml` | `mandate.NAME` | none |
| `round-01/source.yml` | `source.NAME.first` | none |
| `round-01/appraisal.yml` | `appraisal.NAME.first` | the source and the mandate |
| `round-01/round.yml` | `round.NAME.first` | the assignment and the appraisal |

The required fields left out of a record are printed after the path of its file. Until they are filled by the reviewer, they are reported as defects by the command `check`. An existing file of the scaffold is replaced only under `--force`: without it, no file is written. A failure to write one file also leaves every file of the scaffold unwritten.

| Option | Description |
| ------ | ----------- |
| `--venue` | Identifier of the venue record linked by the assignment, for the kind `review`. |
| `--output-dir` | Folder that receives the files, by default the current folder. |
| `--force` | Replace the files of the scaffold that exist. |

| Status | Meaning |
| ------ | ------- |
| 0 | The files are written. |
| 2 | No file is written: the name or the venue is no identifier, or a file of the scaffold exists without `--force`. |
| 3 | No file is written: a file cannot be written, such as a target that is a folder. |
| 4 | No file is written: a scaffold shipped by Obelos is defective. |

### `info`

Display the version of the package and the platform.

```sh
obelos info
```
