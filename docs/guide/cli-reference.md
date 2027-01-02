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

Each path is a YAML file, or a folder whose YAML files are read at every depth. Files and folders whose names start with a dot are left out. Two kinds of records are read: the records of Obelos, and the records of Logismos cited by them. Each record cited must belong to one of the paths, even when its address names another repository. The only exception is a criteria set shipped with Obelos, which is always read.

| Status | Meaning |
| ------ | ------- |
| 0 | No rule is violated. The report can still hold points to read again. |
| 1 | At least one rule is violated. |
| 2 | A path does not exist, or no path holds a record. |

### `report-documents`

Write one resolved record per document of the report of a round. Each document can then be typeset by a template from its record alone.

```text
obelos report-documents ROUND PATHS... --output FOLDER
```

The round must be named by its identifier in the argument `ROUND`. The paths are read as by the command `obelos check`. One file is written for each document uploaded by an answer of the round, and named after the identifier of the document. Each file holds a record of the contract `obelos:report-document@3`. That record holds the findings selected by each section with their severity, the printed reference of each comment, and the labels of each passage cited. Each comment presents one open finding, or one group of findings in a section whose field `numbering` holds `groups`. In each text, the citation of a finding is replaced by the reference of the comment that presents this finding, and the citation of a work by the bibliographic citation recorded for that work. The pattern of a printed reference can be overridden in a document of the round, under the key `reference_patterns`.

The files are written despite a violated rule on the relations between the records, the last stage of the check. Each violation is displayed as a warning and listed in each file. A warning is also displayed for each cited passage that has neither a source label nor a title. Such a passage is printed by a template as its identifier in words, without the capitals and the hyphens of compounds. To fix the exact words printed for the passage, give it a title. A defect found in an earlier stage stops the command before any file is written. The command is also stopped by the violation of one of two rules:

- no two entries of the round exclude each other, such as a point both shown and omitted, or a finding with both a change and an argument against any change;
- no open point reaches another reader of the report without reaching the authors.

The output folder must lie outside the paths given to the command `obelos check`. A resolved record has no identifier, so it would be reported as a defect by this command.

| Option | Description |
| ------ | ----------- |
| `--output`, `-o` | Folder that receives the files. An absent folder is created, and a file of the same name is replaced. |

| Status | Meaning |
| ------ | ------- |
| 0 | The files are written. The output can hold warnings. |
| 1 | No file is written: one of the two rules above is violated, a defect found before the rules of rounds stops the check, a selected point cites an undeclared passage or criterion, or a text cites a finding presented under no reference by the document, or a work not identified by the appraisal. |
| 2 | A path does not exist, or the records read hold no round of that identifier. |

A resolved record can be typeset in LaTeX or in Markdown through a template by the converter [Metaplasmos](https://github.com/esther-poniatowski/metaplasmos). A default template is shipped with Obelos. With this template, each open finding is printed in the comment form of the [report drafting](peer-review/report-drafting.md) guide. Metaplasmos is installed with the optional dependencies `templates` of Obelos. To convert the document `assessment` with the default template, write the following specification file:

```yaml
read:
  records:
    templates:
      obelos:report-document@3:
        package: obelos
        path: data/report-document/templates/report-document.md.j2
chapters:
  - file: documents/assessment.yml
```

A template is selected by Metaplasmos from the exact contract of the record. Earlier versions of Obelos wrote their records under the contract `obelos:report-document@1` or `obelos:report-document@2`. For such a record, the specification file must give the same template entry under its contract, together with any parameter set. To replace the default template with another one, give the path of this other template in the specification file, in place of the package entry.

The form of the references after the statement of an overview entry is set by the parameter `reference_form` of the default template. With the value `parenthesized`, the default, the references are printed between parentheses before the final period of the statement: `the claim does not follow (M1, M2).` With the value `sentence`, they are printed in a sentence after the unchanged statement: `the claim does not follow. See M1, M2.` A value other than the default must be set in the specification file, under the contract of the record:

```yaml
read:
  records:
    parameters:
      obelos:report-document@3: {reference_form: sentence}
```

The template contract declared by the default template is `metaplasmos:record-template@2`. A Metaplasmos revision that reads this contract is installed with the optional dependencies `templates`. With an older revision, the conversion stops with an error on the contract.

### `scaffold`

Write the records of a new peer review or of a new venue, linked by their identifiers.

Each record receives its identifier, its links to the other records, and its contract at the latest major of its type. The fields filled by the reviewer are left out. The records of each kind are written by one of these commands:

```text
obelos scaffold venue NAME [--output-dir FOLDER] [--force]
obelos scaffold review NAME --venue VENUE [--output-dir FOLDER] [--force]
```

A name must hold lowercase letters and digits, joined by single hyphens, such as `invented-journal`. The kind `venue` consists of two files: the venue record `NAME.yml`, of identifier `venue.NAME`, and its criteria set `NAME.criteria.yml`, of identifier `criteria.NAME`. Both files are shared by the reviews for the venue. The kind `review` consists of seven records in the folder `NAME`:

| File | Identifier | Links |
| --- | --- | --- |
| `assignment.yml` | `assignment.NAME` | the venue named by `--venue` |
| `mandate.yml` | `mandate.NAME` | none |
| `round-01/source.yml` | `source.NAME.first` | none |
| `round-01/synopsis.yml` | `synopsis.NAME.first` | the source |
| `round-01/nomenclature.yml` | `nomenclature.NAME.first` | the source |
| `round-01/appraisal.yml` | `appraisal.NAME.first` | the source and the mandate |
| `round-01/round.yml` | `round.NAME.first` | the assignment and the appraisal |

The required fields left out of a record are printed after the path of its file. A choice among required fields is printed as one entry, such as `terms or symbols or dropped` for the nomenclature. Until the reviewer fills them, the command `obelos check` reports these fields and choices as defects. An existing file of the scaffold is replaced only with the option `--force`. Without this option, no file is written when one of the files exists. A failure to write one file also leaves every file of the scaffold unwritten.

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
