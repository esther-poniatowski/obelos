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

### `info`

Display the version of the package and the platform.

```sh
obelos info
```
