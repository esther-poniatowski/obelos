# ADR 0004: Effects, Passages and Later Versions in the Shared Records

**Status**: Accepted by the researcher and implemented on 2026-12-19, after the [second review](../audits/peer-review-schemas/second-review.md), the [third review](../audits/peer-review-schemas/third-review.md) and a [trial](../audits/peer-review-schemas/trial.md). The schemas keep their version 1, because no consumer had used them. On 2026-12-29, after the comparison with the [vocabulary of peer review](../references/peer-review-vocabulary.md), the statuses of a point became `addressed`, `partly-addressed`, `not-addressed` and `withdrawn`, the results became `criterion_results`, and a criterion result admits `partly-met`. On 2026-12-31, after the open points of the [trial](../audits/peer-review-schemas/trial.md#open-points), the researcher renamed the list `weakened` to `affected` in `obelos:appraisal@3`, since a weakened support is not always a lost one. The same major gives a follow-up entry an optional `passage` of the present source and an optional `evidence`, and the evidence of a reply its `document` and `location`. A point to read again reports a passage affected alone that no part of the synopsis cites.

---

## Problem Statement

Both uses of Obelos compare versions of a work: a submission with its revision, or a preprint with the published article. The shared records lack three contents for this comparison:

- the claims and contributions that a defect weakens, which only the text of `consequence` states;
- the status of the earlier findings in a later version;
- one declaration of each passage, since an appraisal, its part files and a [synopsis](0002-statement-of-the-evaluated-work.md) of the same version each need it.

**Questions to be addressed**:

1. How does a finding name the units that it weakens?
2. How does an appraisal treat the findings of an earlier one?
3. Which record declares the passages?

---

## Decision Drivers

- **No duplication**: an unchanged finding or passage is written once.
- **Reliability**: each open finding, question and concern receives a status, and none disappears.
- **Flexibility**: a comment by another evaluator, without a record in Obelos, can receive a status.

---

## Considered Options

| Question | Option | Reason for or against |
| --- | --- | --- |
| Effect | list beside the text of `consequence` | rejected: an absent list would have two meanings, no effect or no entry |
| Effect | `consequence` with a text and a required list | **chosen**: an empty list states that no claim is weakened |
| Earlier findings | copy of each open finding | rejected: repeats the finding |
| Earlier findings | status that keeps the finding open | **chosen** |
| Point of an entry | one field per type of point | rejected: repeats the type, and can contradict the appraisal |
| Point of an entry | one address, under `point` | **chosen**: the appraisal declares the type of the unit |
| Passages | in each appraisal, as now | rejected: repeated by the part files and the synopsis |
| Passages | in the synopsis | rejected: a finding can need a passage without any synopsis |
| Passages | in the source | **chosen**: a passage belongs to one version of one work |

---

## Conclusions

### Final Answers

1. The field `consequence` holds `statement`, the text, and `weakened`, the list of targets. A claim is weakened when it loses at least one support, even if another support remains. Each target is a main claim or a contribution of the synopsis, a claim in Logismos, or the passage that states the claim.
2. The appraisal receives two fields:
   - `previous`: the earlier appraisal;
   - `follow_up`: one entry for each point left open by the earlier appraisal, and for comments by other evaluators.

   An appraisal leaves three kinds of points open: a finding `not-met` or `undecided`, a question without an answer, and a concern not yet checked. Each entry names its point by one address, under `point`, and the list of the appraisal that declares the unit gives its type. The entry of a finding also settles the questions that the finding cites. A comment by another evaluator is given by its document, its source label and a quotation.

   Each entry gives a status, with either the new findings that justify it or a reason:

   | Status | Point afterwards | Findings cited |
   | --- | --- | --- |
   | `addressed`, `withdrawn` | closed | none that is open, for a finding or a comment |
   | `partly-addressed` | replaced by the new findings | at least one that is open |
   | `not-addressed`, with findings | replaced by the new findings | at least one that is open |
   | `not-addressed`, with a reason | open, and cited by its earlier address | none |

   A point therefore remains open over any number of versions until an entry closes or replaces it. The result of its criterion must cite each open finding, so a criterion cannot be recorded as met while a defect is forgotten. An answer received after the submission of a report is recorded in the next appraisal, so the submitted one does not change.

   The earlier appraisal must concern the same source or one of its earlier versions.
3. The source declares the passages, and names its preceding version in `previous`. The appraisal and the synopsis each name one source, so they cite a passage by its identifier alone.

---

## Implications

- **Coverage**: the field `coverage` becomes a list. Each entry gives a target, the extent `examined`, `partly-examined` or `not-examined`, and a note. The checks applied to one claim, or skipped, therefore keep their link to the claim.
- **Part files**: a checker joins the part files with the main file before it applies any rule. A part file can hold follow-up entries, because an entry cites findings of its own file.
- **Claims that disappear**: an open finding can weaken only claims that the new version dropped. A command then displays a note, because the defect can concern the claim that replaces them.
- **Criterion results**: the field `part_findings` becomes `linked_findings`, and admits the findings of part files and of earlier appraisals.
- **Scales**: a grade receives an optional `source_label`, such as `"3.5"`. Its definition becomes optional, because some venues define no half step.
- **Forms**: Ekphrasis currently checks a passage cited in the same file. After the move, a checker must read the source.
- **Migration**: the invented example and the tests changed. No other record existed.
