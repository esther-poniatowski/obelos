# Second Review of the Peer-Review Schemas

A second independent agent reviewed the decision records 0001 to 0003 on 2026-12-19. The agent designed its own records first, wrote the records of a two-round review, traced five other scenarios, and read the [first review](first-review.md) last.

**Verdict of the reviewer:** the citations and the separate statement of the work can be accepted with changes. The peer-review records must be rejected as written, because the severity rule gives wrong classes in ordinary cases.

## Objections that rejected the grading

The author of the proposal confirmed each objection below in the files.

| Objection | Case | Effect |
| --- | --- | --- |
| A failed `required` criterion was minor. | study without ethical approval; the researcher set this case aside, because ethics concerns the editor, but the objection holds for public code that a venue requires | substantive through the result of the criterion |
| A claim *lost* is not a claim that loses a support. | failed derivation, valid simulations | `weakened`: at least one support lost |
| A severity above minor required an optional record. | the published example | the targets also admit a passage or the whole work |
| A defect was any finding cited by the grading, including an omitted one. | finding undecided for lack of expertise | a defect is defined by its status; the report lists the omissions |
| An unresolved and unchanged defect disappeared in the next round. | statement of novelty left unchanged | the status keeps the defect open |
| The effect and the status of earlier findings also serve literature assessment. | preprint and published article | [ADR 0004](../../adr/0004-appraisal-across-versions.md) |
| The options compared omitted a division of the content. | | fourth option of [ADR 0003](../../adr/0003-peer-review-records.md), chosen |

## Other objections

| Objection | Verified | Effect |
| --- | --- | --- |
| A change and an argument against any change could coexist. | yes | reported as contradictory |
| Alternative and joint changes were indistinguishable. | yes | joint changes are separate entries, and alternatives share one entry; the structure of nested sets proposed by the reviewer was not needed |
| The references and the comments of other reviewers had no stated form. | yes | Anagraphe targets; document, source label and quotation |
| One synopsis for several versions mixed contents of different versions. | yes | one synopsis per version, which states only the changes |
| The comparison of the reconstruction with the synopsis was unfair. | yes | scores revised, and the difference stated |
| The passage of each claim and the extent reconstructed had no place. | yes | `central_claims` and `coverage` |
| The central claims were not marked. | yes | `central_claims` |
| The form omitted `mandatory`. | yes | field added |
| The bound on the grade of support cannot be checked. | yes | check removed |
| Questions had no route to the report, and a late answer changed a submitted appraisal. | yes | comments cite questions; the next appraisal records the answer |
| The assignment repeated the source and the mandate. | yes | both removed |
| The `outcome` was forbidden in a peer review. | yes | `outcome` kept |
| The extent of the loss, one support or all, must be stored. | no: no rule reads the extent, and Logismos reports the remaining supports | not adopted |

## Cases applied to the revised rules

A script outside the repository applied the revised rules to the cases below. The expected class comes from the method of Geonexus.

| Case | Result |
| --- | --- |
| Missing public code, criterion required | major |
| Finding under a required criterion that is met for the whole work | minor |
| One of two supports lost | major |
| Undefined error bars | minor |
| Finding undecided for lack of expertise | not a defect |
| Undecided finding that the authors can settle, with a weakened claim | major |
| Change and argument against any change on one finding | reported |
| No change within the approach | decisive |
| Weakened claim without a requested change, as in a grant review | substantive |
| Earlier defect without a status | reported |
| Defect unresolved over two later rounds, without a copy | remains decisive |

## Limits

The author of the revised rules also wrote the script, so the trial shows their consistency and not their independence. The [trial of the peer-review records](trial.md) applies the rules to complete records.
