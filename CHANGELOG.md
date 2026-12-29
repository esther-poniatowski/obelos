# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Package scaffold with a diagnostics command, and the record model.
- Schemas of the source, the synopsis, the approach, the nomenclature, the criteria set, the mandate and the appraisal.
- Schemas of the peer-review records: the venue, the assignment and the round.
- Command `obelos check`, which validates the records and displays the severity of each open finding.
- Example of a complete evaluation, the review of an invented manuscript.
- Approach and nomenclature of three published studies.
- Documents of a report in the round, with their sections, the files that answers upload and the messages outside the form; references of a change; overview of an appraisal; a note for a major finding that weakens no claim.
- Identity transparency of a venue, with a check that the source names no author at a double- or triple-anonymized venue; actions required of a reviewer who suspects misconduct.
- Criteria on prior work, with a check that a finding of an unmet criterion of this kind cites another work.
- Guide of a peer review, from the invitation to the submitted report, with its rules of judgment.
- Shipped criteria sets, the checks of a claim by the type of its supports and the scales of support and significance, which `obelos check` reads beside the records given.
- Record registry of the shipped sets, so that a record of another repository cites them under `repository: obelos`.

### Changed

- The roles of a change are `blocking` and `non-blocking`, in place of `condition` and `correction`.
- The decisive findings of a round are listed under `fatal_flaws`, in place of `without_remedy`.
