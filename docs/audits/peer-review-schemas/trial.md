# Trial of the Peer-Review Records

The trial applies the decisions [0002](../../adr/0002-statement-of-the-evaluated-work.md), [0003](../../adr/0003-peer-review-records.md) and [0004](../../adr/0004-appraisal-across-versions.md) to complete records with invented content. The [schemas](../../../src/obelos/data/schemas/) validate each record, and the modules [shared_rules](../../../src/obelos/shared_rules.py) and [peer_review](../../../src/obelos/peer_review/rules.py) apply the rules that relate several records. The [records](../../../tests/records/) and the [test of the rules](../../../tests/test_obelos/test_record_rules.py) belong to the test suite since the acceptance of the decisions. The journal situation continues the [published example](../../../examples/pooling-of-correlated-noise/README.md).

A first trial, on 2026-12-19, preceded the [third review](third-review.md). Its script displayed the severities without comparing them with expected ones, so its success did not support the severity rule. The results below come from the test suite, after the corrections of the third review.

## Situations

| Situation | Contents tested | Severity |
| --- | --- | --- |
| Journal, two rounds | synopsis of a revision, five earlier findings with the four statuses, a request of the editor | first round: three major, two minor; second round: one major, one minor |
| Conference, reply without a new version | half grades, a question to the authors, information given in the reply alone | first round: one major; after the reply: one minor |
| Grant application | no requested change, marks hidden from the applicants, earlier reviews ignored | none |
| Resubmission of a proof to a new reviewer | no synopsis, comments by another reviewer, a step of a derivation | one decisive |
| Preprint and published article | no venue and no round | none |
| Data set article | part file, low grade without a status, open concern | two major, two minor |
| Theorem, three rounds | claim narrowed by the authors, defect and question open over two versions | first and second round: one major; third round: none |

## Results

- **Valid records**: the schemas and the checker accept the records of the seven situations.
- **Severity**: the 17 findings open in the rounds have the expected class, or no class for the grant. The author wrote the expected classes before the run, from the severity table of Geonexus. The four classes of the data set article are those given by the third reviewer.
- **Sensitivity of the severity**: the classes differ from the expected ones as soon as the roles of the changes are exchanged, or the argument against any change is removed. The first trial accepted a rule that made every defect major.
- **Planted defects**: the tests report each defect planted one at a time, and a test verifies that every rule has at least one planted defect.

The cases that defeated the former rules now have the expected result:

| Case | Former result | Present result |
| --- | --- | --- |
| Wrong sentence in the abstract, required criterion | major | minor |
| Unusable protocol, contributory criterion | minor | major |
| Defect whose claim the authors narrowed | minor, without a message | major, with a note |
| Second round without a link to the first | accepted | reported |
| Question left open in the second round and absent from the third | accepted | reported |
| Question to the authors that no comment contains | accepted | reported |
| Part file | failure of the checker | defects included in every rule |

## Open points

The researcher settled the five points on 2026-12-31, in `obelos:appraisal@3` and `obelos:round@3`. Each point below ends with its settlement, and the [record model](../../internals/record-model.md) describes the fields.

- **Repeated change.** A defect that remains open over two rounds needs a change in each round. If the request is identical, its text is written twice, as in the records of the theorem. *Settled*: a change can repeat an earlier change under `repeats`.
- **Location in the new version.** An unresolved finding keeps the passage of the earlier version, whose numbering can differ from the new one. An optional passage in the follow-up entry would give the new location. *Settled*: a follow-up entry can give the `passage` of the new version and the `evidence` of its reason.
- **Source of a reply.** The reason of a status can quote the reply of the authors, but no field locates the quotation in the reply. *Settled*: the evidence of a reply names its `document` and its `location`.
- **Grade and status.** No rule reports a grade below the minimum beside a status `met`. *Settled*: a status `met` or `not-met` that contradicts the grade and the threshold is a defect.
- **Passage of a claim.** No rule can verify that a passage listed under `weakened` states a claim. *Settled*: a passage affected alone that no part of the synopsis cites is a point to read again.

## Limits

The author of the rules also wrote the records and the checker. The severity now follows from an entry of the evaluator, so the comparison tests whether the records express the intended class, and not whether the judgment is right. The forms of Ekphrasis have not read the new schemas. No actual review was used.
