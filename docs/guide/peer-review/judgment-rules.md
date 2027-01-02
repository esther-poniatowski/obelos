# Judgment Rules

In every phase of a review, the kind of a judgment, the weight of a defect, the recommendation and the grades are decided by the rules below. Each rule is stated once, here, whereas the fields that receive the results are defined in the [record model](../../internals/record-model.md).

## Kinds of judgment

Each judgment of the reviewer takes one kind, and each kind has one place in the records:

| Kind | Condition | Record |
| --- | --- | --- |
| defect | The work needs a change before a claim, the claimed contribution or a passage can stand as stated, such as an unsupported step, an omitted prior work or an undefined notation. | a finding with the status `not-met`, or `undecided` when the work gives too little to verify the step |
| confirmation | A main claim passes a check applied to it, or the claimed contribution satisfies a criterion of the venue. | a finding with the status `met` |
| optional addition | An addition within the scope of the study would strengthen a claim, and every claim holds without it. | a change of the round with a target and a benefit, and without findings |

An addition that a claim needs in order to hold makes a defect of that claim, whereas an addition that strengthens a claim that already holds makes an optional addition. For example, a missing control that could exclude the only alternative explanation makes a defect, and a test on a second data set makes an optional addition.

## Basis of a defect

The basis of a defect fixes the statement of the defect in its comment:

- *demonstrated*: the work, a derivation, a counterexample or prior work establishes the defect, including an absence such as a missing control;
- *not verifiable*: the work gives too little to verify a step, such as an omitted step of a derivation, so the finding is `undecided` and asks a question of the authors;
- *judged*: the defect rests on the comparison of the reviewer with prior work or with the criteria of the venue, such as a significance below the standard of the venue.

A part of the work left unchecked by the reviewer, for lack of time or of expertise, makes no finding. This part must be recorded under `coverage` of the appraisal as `partly-examined` or `not-examined`, and named in the report to the editors ([parts not checked](https://www.cs.princeton.edu/~jrex/teaching/spring2005/fft/reviewing.html)).

## Substantive defects

A defect is *substantive* when, as long as the defect stands, a main claim loses a support, or the claimed contribution loses its novelty or fails a criterion of the venue. A support is lost when it no longer establishes the claim. A claim that rests on two supports, such as a derivation and simulations, loses a support when either of them is lost. These claims and contributions must be listed under `affected` in the consequence of the substantive defect.

A defect that weakens a support and leaves it standing is not substantive, and its list `affected` must be empty. For example, undefined error bars leave a simulation supporting its claim when the effect shown exceeds any plausible variability across runs.

## Severity and role of a change

The *approach* consists of the models, the data and the methods recorded in the reconstruction ([major and minor issues](https://explore.plos.org/reviewer-resources/how-to-write-a-peer-review), [necessary and suggested changes](https://www.cs.princeton.edu/~jrex/teaching/spring2005/fft/reviewing.html)). A narrower claim counts as a change within the approach whenever the existing support covers it. A critical defect is a *critical flaw*, the term given by reviewer guides to a flaw that persists in every revised version.

Each defect must receive the first severity whose condition holds. The place of the defect in the round is decided by this severity, and the displayed severity is derived from that place by the command `obelos check` ([ADR 0003](../../adr/0003-peer-review-records.md)):

| Severity | Condition | Place in the round |
| --- | --- | --- |
| critical | No change within the approach removes the defect. | listed under `critical_flaws`, with the argument |
| major | The favorable advice of the reviewer depends on the change, because a main claim loses a support or a required criterion of the mandate fails. | cited by a change with the role `blocking` |
| minor | No other condition holds. | cited only by changes with the role `non-blocking` |

A suggestion outside the scope of the study or of the criteria of the venue makes no change, and must stay out of the report ([out-of-scope requests](https://explore.plos.org/reviewer-resources/how-to-write-a-peer-review)). At a venue that requests no changes, such as a funding agency, an open defect is cited by no change, and its severity is `none`.

## Recommendation

The recommendation follows from the first row whose condition holds. The decisions named in the rows are those of a journal. At another venue, the reviewer must select the option of the form whose description matches the row, such as an acceptance or a rejection at a conference ([recommendation categories](https://journals.aps.org/prb/referees/advice-referees-physical-review), [taxonomy of referee reports](https://www.grid.ucy.ac.cy/assets/files/resources/guide4newReferees.pdf)):

| Condition | Recommendation |
| --- | --- |
| A critical flaw exists. | reject |
| The blocking changes together replace the approach or the main conclusion. | reject with resubmission |
| A blocking change exists. | major revision |
| A non-blocking change exists. | minor revision |
| No other row holds. | accept |

## Grades of support and significance

The work can be graded on two criteria by the shipped [scales of strength of support and significance of findings](../../../src/obelos/data/criteria/assessment-scales.yml), taken from the [eLife assessment vocabulary](https://elifesciences.org/inside-elife/db24dd46/elife-s-new-model-what-is-an-elife-assessment). The most severe defect whose list `affected` names a main claim bounds the grade of `strength-of-support`: such a critical defect gives `inadequate`, such a major defect gives at most `incomplete`, and minor defects alone give at most `solid`. A defect that affects no main claim, such as a defect of novelty, leaves this grade unbounded. Above `solid`, the grade compares the methods with the current state of the art, a judgment of the reviewer. The bound belongs to this guide, since the cited scale states none.

The criterion `significance-of-findings` must be selected in the mandate only when the criteria of the venue include significance.

## Earlier points

In a revision round, each point left open by the earlier appraisal must receive a status under `follow_up`, as defined in [ADR 0004](../../adr/0004-appraisal-across-versions.md). An earlier optional addition receives no status, since the authors may decline it. An earlier confirmation stays valid for each claim left unchanged by the revision. A new defect unrelated to a change of the revision must stay out of the report, unless it is critical or major. A defect carried from the earlier round is not new ([new concerns in a revision](https://opg.optica.org/content/reviewer/cert/module/after-review/lessonid/1), [revision after revision](https://www.cs.princeton.edu/~jrex/teaching/spring2005/fft/reviewing.html)).

## Order of findings

The findings of a round, and the comments that present them, should follow this order:

1. the critical and major defects, by severity, and within a severity by their consequence for the main claims;
2. the minor defects, in the order of the work;
3. the optional additions;
4. the confirmations, in the order of the claims, which reach the report through the overview.
