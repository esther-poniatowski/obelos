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

The argument `ROUND` names the round by its identifier, and the command reads the paths as the command `check` reads them. The command writes one file for each document uploaded by an answer of the round, and names the file after the identifier of the document. Each file holds a record of the contract `obelos:report-document@1`. That record holds the findings selected by each section, with their severity and their printed reference, and the labels of each passage cited. A document of the round can override the pattern of a printed reference under `reference_patterns`.

The command writes the files despite a violated rule. The command displays each violation as a warning, and each file lists the violations. Two rules stop the command before it writes any file: no point is both shown and omitted, and no point is hidden from the authors.

The output folder must lie outside the paths given to the command `check`. A resolved record has no identifier, so `check` would report it as a defect.

| Option | Description |
| ------ | ----------- |
| `--output`, `-o` | Folder that receives the files. The command creates it and replaces a file of the same name. |

| Status | Meaning |
| ------ | ------- |
| 0 | The files are written. The output can hold warnings. |
| 1 | No file is written: a visibility rule is violated, a defect found before the rules of rounds stops the check, or a selected point cites an undeclared passage or criterion. |
| 2 | A path does not exist, or the records read hold no round of that identifier. |

### `info`

Display the version of the package and the platform.

```sh
obelos info
```
