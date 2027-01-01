# ADR 0006: Report Documents and Overview

**Status**: Accepted by the researcher on 2026-12-24, and implemented within version 1 of the formats, which no consumer holds a record of. The decision extends [ADR 0003](0003-peer-review-records.md) and keeps its severity. On 2026-12-29, after the comparison with the [vocabulary of peer review](../references/peer-review-vocabulary.md), the sending of the report became `completion`, the sections gained the contents `strengths` and `questions`, and the documents of the venue take the types of Crossref and JATS4R. On 2026-12-30, the implication "Writing the documents" followed the reader of YAML records that Metaplasmos added. On 2026-12-31, four fields moved to `obelos:round@3`, since a consumer holds records of `obelos:round@2`: the theme `text` and `change_labels`, the section `locations` and the change `title`. The round had added these fields after the first record of that consumer. On 2027-01-01, the implication "Writing the documents" stopped naming one version of the template contract. The implication now points to [ADR 0008](0008-wording-of-the-report-templates.md) for the fixed text of the default templates. Also on 2027-01-01, the command `report-documents` was added to the implications "Writing the documents" and "Grouping by concern", since it writes the resolved records and computes the groups by concern. The link of the first implication to the Metaplasmos decision moved to commit 9546003.

---

## Problem Statement

A review sent to a journal often reaches the venue as documents: for instance, two PDFs uploaded in a field of the form, and a short comment in a text field that displays no mathematics. Before this decision, the round recorded the answers to the form, but not the documents, their sections, the files uploaded, the limits of a field or the messages exchanged outside the form. The appraisal held no summary of the judgment by main claim, and a change could not suggest literature. A report also groups its findings: by themes that the evaluator names in one section, and by the claims that they weaken in another.

**Questions to be addressed**:

1. Which record describes the documents of a report, their sections and their delivery?
2. Which record holds the summary of the judgment by main claim?
3. How does a record show the effect of a finding on the claims beside its severity?
4. How does a change suggest literature?

---

## Decision Drivers

- **No duplication**: each finding and each change is written once, and a document cites them.
- **Reliability**: the checker knows which findings and changes a document shows to the authors, so the rules on omission and visibility still apply.
- **Flexibility**: each section of a document selects and groups its findings on its own, and a venue may receive text, files or both.
- **Decoupling**: the shared appraisal holds no term of peer review, since the assessment of the literature needs a summary by claim as well.

---

## Considered Options

For the documents:

1. **Report record**: a new record lists the documents and their sections, and names the round.
2. **Documents in the round**: the round lists its documents, and its answers upload them.
3. **Converter configuration**: the specification of the converter that typesets the report lists the sections, and Obelos records no section.

For the effect of a finding:

1. **Severity from the effect**: a finding is major when it weakens a claim.
2. **Severity from the advice, effect beside it**: the severity follows from the field `role` of the changes, as in ADR 0003, and the list `affected` of the finding states its effect.

---

## Analysis of Options

| Driver | Report record | Documents in the round | Converter configuration |
| --- | --- | --- | --- |
| No duplication | medium: the record and the round cite each other | high | high |
| Reliability | high | high | low: the checker cannot see what a document shows |
| Flexibility | high | high | medium: one grouping per converter |
| Decoupling | high | high | low: the converter learns the records |

The [third review](../audits/peer-review-schemas/third-review.md) showed that a severity derived from the effect is wrong in both directions. A wrong date that fails a required criterion is major, whereas an unusable protocol under a contributory criterion is minor, and a defect becomes minor when the authors narrow the claim that it weakens. The reviewer guides consulted on 2026-12-24 use both readings of the labels. [Walker (2017)](https://depts.washington.edu/dbpeds/PEER%20REVIEW%20(Bill%20Walker%202017).pdf) and [PLOS](https://plos.org/resource/how-to-write-a-peer-review) define a major issue by its effect on the validity of the conclusions. The [Taylor & Francis checklist](https://euraxess.ec.europa.eu/sites/default/files/excellence-in-peer-review-review-checklist.pdf) and the [eLife reviewer guide](https://reviewer.elifesciences.org/reviewer-guide/review-process) define it by the dependence of publication on the change.

---

## Conclusions

### Decision

**Chosen options**: documents in the round, and the severity from the advice with the effect beside it.

The **round** gains:

| Field | Content |
| --- | --- |
| `documents` | each document with its title and its sections in order |
| `documents[].sections` | each section with its content (`text`, `overview`, `findings`, `additions`, `literature` or `argument`), an optional text, and for findings the selection by `severities` or by name, and the grouping `themes` or `concern` |
| `answers[].files` | the files uploaded in a field, each with the document that it holds |
| `correspondence` | the messages exchanged with the venue outside the form, each with its location and subject |
| `changes[].references` | the works that a change asks the authors to cite or to discuss |

The **venue** marks the fields of the form that receive files, under `files`, and states their limits under `constraints`.

The **appraisal** gains `overview` in its main file: one entry per main claim or contribution of the synopsis, or for the whole work, with the statement of the evaluator and its key findings.

The severity keeps the rule of ADR 0003. The command `obelos check` lists, among the points to read again, a minor finding that weakens a claim, and a major finding that weakens none.

An optional addition with references suggests literature. A role for optional changes that cite a defect is not added, since the optional addition already covers a suggestion without a defect.

### Checks

- **Delivery**: a file names a document of its round, each document is uploaded, and only a field that receives files holds files.
- **Themes**: in a section grouped by themes and selected by severity, each finding selected belongs to a theme, and each finding of a theme is selected.
- **Presentation**: the findings and the changes that an uploaded document presents count as shown to the readers of its field, so a change presented by a document needs no comment.
- **Overview**: an entry judges a part of the statement of its version, or the whole work.

### Final Answers

1. The round describes the documents and the answers that upload them.
2. The main file of the appraisal holds the overview.
3. The severity follows from the advice, the list `affected` states the effect, and a note reports each disagreement.
4. A change cites its references, and an optional addition with references suggests literature.

---

## Implications

- **Writing the documents**: a YAML record is read by [Metaplasmos](https://github.com/esther-poniatowski/metaplasmos), the converter that typesets the documents, through a template. That template follows a version of the contract `metaplasmos:record-template`, as stated in the [decision of Metaplasmos on the reader of YAML records](https://github.com/esther-poniatowski/metaplasmos/blob/9546003/docs/adr/0003-records-reader.md). Therefore, a resolved record is written by the command `report-documents` for each document uploaded by an answer of a round. That record holds the derived values of the round: the severity of each open finding selected by the document, and the selected and grouped findings of each section. [ADR 0008](0008-wording-of-the-report-templates.md) fixes who sets the fixed text of the default templates.
- **Grouping by concern**: the groups of each section grouped by `concern` are computed by the command `report-documents`, and written in the resolved record.
- **Argument section**: a section presents a record `logismos:argument`. The format that holds a reconstructed argument, `argument` or `argument-graph`, awaits the answer of Logismos.
