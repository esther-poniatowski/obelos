# Peer Review

This guide prepares a review for a journal, a conference or a funding agency, so that each comment of the report traces back to a located finding. Each phase states what the reviewer decides, and which record and field receive the result. The records of every evaluation are defined in the [record model](../../internals/record-model.md), and the records specific to a peer review in [ADR 0003](../../adr/0003-peer-review-records.md).

> [!IMPORTANT] Venue and editors
> The *venue* is the journal, the conference or the funding agency that requests the review. The *editors* are the persons who decide for the venue: the editor of a journal, the chairs of a conference or the panel of an agency.

> [!IMPORTANT] Reports and comments
> The *report to the authors* gathers the answers of the fields of the report form read by the authors. The *report to the editors* gathers the answers read by the editors alone. A *comment* is one numbered part of an answer: it presents an issue to its readers, whereas a finding records the judgment of the reviewer.

> [!IMPORTANT] Review rounds
> A round covers one submission of the work, or one reply of the authors, from the request of the editors to the submitted report. A revision round follows the same phases as the first round, and adds the steps labeled **Revision round**.

## Phases

1. [Review assignment](assignment.md): decides whether to review a work, and records the terms of the review before the work is read
2. [Reconstruction](reconstruction.md): states the question, the contribution and the main claims of the work in the terms of its authors, before any judgment
3. [Claim assessment](claim-assessment.md): tests the support of each main claim against located passages of the work
4. [Overall assessment](overall-assessment.md): judges the contribution, gives each requested change its role, and states the outcome of the round
5. [Report drafting](report-drafting.md): turns the findings of a round into the answers of the report form and the documents of the report
6. [Report submission](submission.md): delivers the report to the venue and closes the round

## Rules

- [Judgment rules](judgment-rules.md): decides the kind of a judgment, the role of a change, the recommendation and the grades, once for every phase

## Example

- [Review of an invented manuscript](../../../examples/pooling-of-correlated-noise/README.md): shows the records of one evaluation, from the criteria to the outcome
- [Two rounds of the invented review](../../../tests/records/journal.yml): shows the venue, the assignment and two rounds with their changes and answers
