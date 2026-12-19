# First Review of the Peer-Review Schemas

> [!NOTE]
> The column *Effect* gives the answer of the first revision. The [second review](second-review.md) replaced the grading record.

An independent agent reviewed the first proposal on 2026-12-19. The agent wrote its own design before reading the proposal, and read Obelos at the commit `9e15858`. The first proposal placed the severity and the requested changes on the comments of the report, and left the question, the approach and the contributions without a record.

**Verdict of the reviewer:** the separation between shared and peer-review records holds, whereas the place of the severity breaks the grading rules.

## Objections

The column *Verified* states whether the author of the proposal confirmed the objection in the files.

| Objection | Verified | Effect |
| --- | --- | --- |
| A comment and a change are not the same unit: one finding may support several comments. | yes | changes named in the grading |
| One severity per comment erases the class of each defect, and the class is needed before drafting. | yes | severity per finding |
| Several major changes can together justify a rejection, which the highest severity does not show. | yes | stated in the reason of the recommendation |
| The claims that lose their support had no field. | yes | field of the grading |
| The recommendation stood in a record that cannot depend on the severity. | yes | moved to the grading |
| The severity rules read the approach, which had no record. | yes | [ADR 0002](../../adr/0002-statement-of-the-evaluated-work.md) |
| A defect *not verifiable* is `undecided`, but the proposal defined a defect as `not-met`. | yes | a defect is either one, once graded |
| The target refused a support, and a claim without a passage. | yes | [ADR 0001](../../adr/0001-citations-in-an-appraisal.md) |
| Two criteria with the same identifier could be selected. | yes | [ADR 0001](../../adr/0001-citations-in-an-appraisal.md) |
| A criterion result cannot cite a finding of an earlier appraisal. | in part: the schema admitted the citation, and its description excluded it | field `linked_findings` |
| The checks applied to each claim need a structured field. | rejected at first, then confirmed by the second review: the text is free, but each entry is linked to its claim | `coverage` becomes a list |
| Comments had no stated link to the fields of the form. | yes | comments placed under a field |
| The assignment cited neither the work nor the mandate, and the round held judgments. | yes | both links added; judgments moved to the grading |
| The actions for competing interests and misconduct, and the target of an extension, were missing. | yes | venue, and changes; misconduct was removed later, because it concerns the editor |
| An answer received after submission modifies the submitted appraisal. | yes | recorded in the appraisal of the next round |

## Points in agreement

The reviewer and the author reached these choices separately or without objection: one status per earlier finding, the name `assignment`, the omission of the institutions, readers as a list, and shared fields for the question, the approach and the contributions.

## Unverified points

The reviewer inferred the needs of conferences and funding agencies without a source. The [practices of review venues](../../references/review-practices.md) answer this point in part. No existing review was migrated to the proposed records.
