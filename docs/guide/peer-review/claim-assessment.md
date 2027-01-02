# Claim Assessment

The results of the claim assessment are recorded as *findings* in the appraisal. A finding applies one criterion of the mandate to one target, such as a passage, a claim of the argument or the whole work, and gives the criterion a status: `met`, `not-met` or `undecided`. A concern noted during the reconstruction becomes a finding only once it is checked against the work. The weight of each finding is decided later, in the [overall assessment](overall-assessment.md), so no role and no severity is chosen in this phase. The kind of each judgment is decided by the [judgment rules](judgment-rules.md).

## Earlier findings

In a revision round, the reviewer should examine the earlier findings first, because they locate the claims changed by the revision ([reviewing a revised manuscript](https://authors.wiley.com/Reviewers/journal-reviewers/how-to-perform-a-peer-review/reviewing-revised-manuscripts.html)). Each point left open by the earlier appraisal must receive a status, by the rule *Earlier points* of the [judgment rules](judgment-rules.md). The earlier findings should be examined in this order:

1. **Revision round:** match each comment of the earlier report with its findings, through the changes and the findings cited by the comment.
2. **Revision round:** compare each change of the earlier round with the revised work and with the response of the authors to its comment.
3. **Revision round:** for each change declined by the authors, check whether their response shows the earlier finding to be mistaken.
4. **Revision round:** record under `follow_up` the status of each earlier point, with the findings of this round that justify it, or with a reason that cites the revised passage or the response.
5. **Revision round:** add each claim that depends on a change to the claims tested in the section *Claim tests*.

## Claim tests

The claim tests record the findings on the support of each claim:

1. Select the next main claim within the agreed scope, or the next claim added under *Earlier findings*.
2. Add to the mandate the criteria of the [checks of a claim by the type of its supports](../../../src/obelos/data/criteria/claim-checks.yml) whose support types the claim has, and the check `wording-within-support`, which applies to every claim. Give each check the weight `contributory`, unless the venue requires it. A mandate must select each identifier only once, so a check whose identifier is already used by a criterion of the venue must be selected from one set only. Apply each check to the claim. Skip a check when its object is absent from the support, such as a comparison of methods in a work that compares none.
3. Record under `coverage` an entry with the claim as its target, the extent `examined` or `partly-examined`, and the checks skipped and the derivation steps derived again in its note, for the report to the editors.
4. Check each concern that bears on this claim, and give it the status `confirmed` with the findings that confirm the doubt, or `dismissed` with the reason.
5. Verify each flaw that could defeat a main claim against the work, its supplements and the most favorable reading of the argument.
6. Record each defect as a finding with the status `not-met`. Its reasons against the target must cite their evidence: a passage, another work, a check of the reviewer or a reply of the authors. Its consequence must list under `affected` the claims and the contributions affected by the defect, by the rule *Substantive defects* of the [judgment rules](judgment-rules.md). To trace a rejected premise or step, select its address in the field `rejected` and omit the field when the author only needs to clarify the text. In Ekphrasis, the blocked and the available supports are listed in the [support report](https://github.com/esther-poniatowski/obelos/blob/62da891542458619483e0772bc33297e7ba9bca4/docs/internals/record-model.md#findings), whereas the affected claims must be recorded by the reviewer in the list `affected`.
7. Record a step left unverifiable by the work as a finding with the status `undecided` and its consequence. Add a question addressed to the authors, and cite it under `questions` of the finding.
8. At a venue that requests changes, record each optional addition that could strengthen the claim, as defined in the [judgment rules](judgment-rules.md).
9. Examine each request of the editors under `requests` of the round, and record a finding for each answer that reveals a defect of the work.
10. Record each check passed by the claim as a finding with the status `met`, and its reasons for the target.
11. Return to step 1 until no claim remains to test and every concern has a status.
12. Read the work again for unclear passages that could change the interpretation of a reader, such as an undefined notation. Record each one as a defect under the criterion of presentation of the venue, or under a criterion of the evaluator when the venue states none ([presentation criteria](https://journals.aps.org/prb/referees/advice-referees-physical-review)).

Each criterion of the shipped checks asks one question of the support of a claim, and its test names the action that answers the question.

In the invented example, the finding on the approximation applies a criterion of the set of the example, and cites two passages as evidence for its reason against the target:

```yaml
- id: neglected-covariances-at-large-size
  title: Neglected covariances in large populations
  target: {passage: approximate-variance}
  criterion: controlled-approximations
  criterion_status: not-met
  reasons:
    - stance: against
      statement: The neglected sum exceeds the retained sum in every population of more than 101 neurons.
      evidence:
        - passage: variance-with-covariances
        - passage: uniform-covariance
```
