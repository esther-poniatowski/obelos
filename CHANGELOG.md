# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- A finding in `obelos:appraisal@2` can target one or more claims under `target.claims`. Each entry links to its supporting reasonings in the arguments selected by the round.

- Package scaffold with a diagnostics command, and the record model.
- Schemas of the source, the synopsis, the approach, the nomenclature, the criteria set, the mandate and the appraisal.
- Schemas of the peer-review records: the venue, the assignment and the round.
- Command `obelos check`, which validates the records and displays the severity of each open finding.
- Command `obelos scaffold`, which writes the linked records of a new peer review, with the synopsis and the nomenclature of its first round, or of a new venue and its criteria set, each at the latest major of its type.
- Example of a complete evaluation, the review of an invented manuscript.
- Approach and nomenclature of three published studies.
- Schema `obelos:approach@3`: a component can cite a list of distinct passages in place of one passage. An appraisal of major 3 cannot cite a part of such a record.
- Schemas `obelos:appraisal@4`, `obelos:round@4` and `obelos:report-document@2`: each field names a cited record type of Obelos without a major, as in `obelos:approach`, and admits every shipped major of that type. An appraisal of major 4 can cite a part of an approach of major 3.
- Schemas `obelos:appraisal@5`, `obelos:approach@4`, `obelos:assignment@2`, `obelos:criteria-set@2`, `obelos:mandate@2`, `obelos:nomenclature@3`, `obelos:report-document@3`, `obelos:round@5`, `obelos:source@3`, `obelos:synopsis@3` and `obelos:venue@2`: each title is a lowercase label and each description a lowercase gloss without a final period, as a form displays them. A field has a title only where the label that a form builds from its key differs, or where the title replaces the title of a definition. Each field names a cited record type of Obelos without a major. Each schema holds the definitions that it took from an earlier major, and validates a record as the major before it.
- Documents of a report in the round, with their sections, the files that answers upload and the messages outside the form; references of a change; overview of an appraisal; a note for a major finding that weakens no claim.
- Identity transparency of a venue, with a check that the source names no author at a double- or triple-anonymized venue; actions required of a reviewer who suspects misconduct.
- Criteria on prior work, with a check that a finding of an unmet criterion of this kind cites another work.
- Guide of a peer review, from the invitation to the submitted report, with its rules of judgment.
- Shipped criteria sets, the checks of a claim by the type of its supports and the eLife scales of strength of support and significance of findings, which `obelos check` reads beside the records given.
- Record registry of the shipped sets, so that a record of another repository cites them under `repository: obelos`.
- Role of the reviewer in an assignment; sections that present the strengths of the work or the questions to the authors; the criterion status `partly-met`; the vocabulary of peer review, which ties each name of the peer-review records to its source.
- Command `obelos report-documents`, which writes the resolved record of each document of a round, and default templates that convert that record through Metaplasmos. The template parameter `reference_form` prints the references of an overview entry between parentheses, as in `(M1, M2)`, or as the sentence `See M1, M2.` Each label prints its title in bold, with the final period inside the bold, and its location follows in parentheses, as in `**M1. Title.** (Section 3)`. The command warns of each cited passage without a source label or a title, which a template prints by its identifier in words.

### Changed

- The command `obelos report-documents` writes records of `obelos:report-document@3`. A specification file of Metaplasmos names the default template and its parameters under that contract.
- The roles of a change are `blocking` and `non-blocking`, in place of `condition` and `correction`.
- The critical findings of a round are listed under `critical_flaws`, in place of `without_remedy`, and their severity is `critical`, in place of `decisive`.
- The names of the peer-review records follow the terms of the sources of peer review: the reader `editors`, the levels `knowledgeable` and `passing-knowledge`, the `threshold` of a criterion, the `completion` of a round, the follow-up statuses `addressed`, `partly-addressed` and `not-addressed`, the `criterion_results` of an appraisal, and the material types of Crossref and JATS4R.

### Fixed

- A value of the wrong type among alternatives, such as a number in place of a change of a round, receives only the message of its type. Before, `obelos check` also reported the fields that the alternatives require, and a fragment of the schema for a value that satisfies several alternatives.
