# Overall Assessment

In the overall assessment, the reviewer must judge the contribution of the work, give each requested change its role, and state the outcome of the round. The support of the main claims and the significance of the contribution can also be graded, on separate scales ([separate scales for significance and support](https://elifesciences.org/inside-elife/db24dd46/elife-s-new-model-what-is-an-elife-assessment)). The grades and the roles follow from the findings of the [claim assessment](claim-assessment.md) and from the findings on the contribution, by the [judgment rules](judgment-rules.md).

## Contribution

Two properties of the claimed contribution are judged, each distinct from a concept used earlier:

- *novelty*, the absence of the claimed contribution from prior work, is judged by the reviewer, whereas the claimed contribution states the view of the authors;
- *significance*, the consequence for the field if the main claims hold, concerns the whole contribution, whereas a substantive defect concerns one claim or one part of the contribution.

The contribution must be judged after the claim tests, because significance is judged on the main claims that remain supported:

1. **Revision round:** apply the next steps only to the parts of the claimed contribution changed by the revision.
2. Search the literature for the closest prior work on each part of the claimed contribution, beyond the references of the work ([related and previous work](https://www.cs.princeton.edu/~jrex/teaching/spring2005/fft/reviewing.html)).
3. If the criteria of the venue include novelty, record a finding `not-met` under the criterion of novelty for each part of the claimed contribution already published. Cite the prior work as evidence ([novelty of claims](https://journals.plos.org/ploscompbiol/s/reviewer-guidelines)). Such a finding is reported as a defect by the command `obelos check` when its criterion sets `cites_prior_work` and no reason against the target cites another work.
4. Record a defect for each closest prior work omitted or misrepresented by the work, under the criterion of the venue on references, or under a criterion of the evaluator when the venue states none. At a venue that requests changes, add a change that names the work under `references` ([distinctions from previous work](https://www.cs.princeton.edu/~jrex/teaching/spring2005/fft/reviewing.html), [adequate references](https://journals.aps.org/prb/referees/advice-referees-physical-review)).
5. If the mandate selects `significance-of-findings`, record the grade of the contribution under `grade` of its result, by the rule *Grades of support and significance*. Name the question answered, the method enabled or the prediction made ([significance for the discipline](https://journals.plos.org/ploscompbiol/s/reviewer-guidelines), [use by other researchers](https://neurips.cc/Conferences/2024/ReviewerGuidelines)).
6. Judge, for each other criterion of the venue, whether the contribution satisfies it, compared with the usual works of the venue. Record a finding `met` for each criterion satisfied, and a finding `not-met` for each criterion failed ([comparison with the average article of the venue](https://www.cs.princeton.edu/~jrex/teaching/spring2005/fft/reviewing.html)).

## Roles and outcome

The reviewer proceeds from the changes to the outcome, by the [judgment rules](judgment-rules.md):

1. At a venue that requests changes, record for each defect a change within the approach that removes it. List under `critical_flaws` of the round, with the argument, each defect removed by no such change.
2. Give each change the role `blocking` or `non-blocking`, by the table *Severity and role of a change*.
3. **Revision round:** list under `omitted` of the round, with the reason, each new defect left out of the report by the rule *Earlier points*.
4. Order the findings of the appraisal by the rule *Order of findings*.
5. Record under `criterion_results` the status of each criterion of the mandate, with the findings that justify it. If the mandate selects `strength-of-support`, record its grade under `grade` of its result, by the rule *Grades of support and significance*.
6. Record under `overview` one entry for each main claim and one for the whole work, each citing the findings that support its statement. The entries that cite findings `met` state the strengths of the work.
7. **Revision round:** cite under `linked_findings` of the criterion results and of the overview entries the earlier findings `met` that remain valid for the claims left unchanged by the revision.
8. State the outcome of the round, its conclusion and its reason.

In the invented example, the first round asks for the restriction of the claim as a blocking change, because the main claim loses its derivation in large populations:

```yaml
- id: restrict-claim
  change: Restrict the claim to populations much smaller than $1/\rho$, or derive the lower bound of the variance.
  findings:
  - id: appraisal.pooling-of-correlated-noise
    unit: neglected-covariances-at-large-size
  - id: appraisal.pooling-of-correlated-noise
    unit: lower-bound-on-variance
  role: blocking
```
