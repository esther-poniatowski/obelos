# Usage

This guide assumes an [installed package](installation.md) and the records of one evaluation. The [record model](../internals/record-model.md) describes these records, and the [review of an invented manuscript](../../examples/pooling-of-correlated-noise/README.md) gives a complete example.

## Validate an evaluation

The command `check` receives every file or folder that holds a record of the evaluation. The criteria and the venue are often shared by several evaluations. In this case, their folder is a second path:

```sh
obelos check peer-reviews/first-submission venues
```

For the two rounds of the invented manuscript, the report shows each appraisal with its outcome, the options selected in the form of the venue, and the open findings by severity:

```text
appraisal.pooling-of-correlated-noise
  Outcome: The evaluator advises against publication of this manuscript.
  round.pooling.first
    Recommendation: Reject
    Severity  Open finding
    major     neglected-covariances-at-large-size
    major     lower-bound-on-variance
    major     earlier-results-on-pooling
    minor     undefined-sampling-error
    minor     code-on-request-only

appraisal.pooling.revised
  Outcome: The evaluator advises publication only after the comparison with the earlier analysis.
  round.pooling.second
    Recommendation: Major revision
    Severity  Open finding
    major     earlier-results-on-pooling
    minor     abstract-keeps-the-general-claim

No defects found.
```

The severity follows from the entries of the evaluator in the round, as the [decision on the peer-review records](../adr/0003-peer-review-records.md) defines it. The value `none` marks an open finding without any change requested. For an appraisal without a round, the report shows the criterion status of each open finding instead.

## Correct a defect

Each defect has one line, with the file, the record, the label of the rule and the description. In the report below, the mandate contains a spelling error in the name of a criterion:

```text
reviews/mandate.yml: mandate.pooling-of-correlated-noise: [reference] the record criteria.theory-with-simulations has no unit code-availabilty
1 defect found.
Not checked because of these defects: the history of the records, the relations between the records.
```

The rules apply in four stages: the form of each record, the addresses, the history of the records, and the relations between the records. A stage relies on the preceding ones, so the command stops after the first stage that finds a defect and names the stages skipped. After the correction, a second run applies the remaining stages.

A report without any defect can hold the section *Points to read again*. Its points violate no rule, but they deserve a check by the evaluator, such as a minor finding that removes the support of a claim.

A round in preparation has defects until each open finding is shown or omitted, and until each mandatory field has an answer. These lines list the work that remains before the submission.
