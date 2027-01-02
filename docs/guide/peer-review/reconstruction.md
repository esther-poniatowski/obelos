# Reconstruction

The reconstruction fixes the claims of the work in the terms of its authors. Therefore, each later judgment tests a claim that the authors recognize. In this phase, the reviewer should fill the passages of the source, the synopsis, the approach and the argument of the authors, and record the first doubts in the appraisal.

> [!IMPORTANT] Main claim
> Each result that the work asserts makes one claim, even when the work offers several supports for it. A claim is a *main claim* when the authors present it as a main result, as the abstract or the summary does. These claims must be listed in the synopsis without any judgment of the reviewer. The division of a long argument into claims remains a choice of the reviewer, who should give each claim one statement that includes its conditions.

> [!IMPORTANT] Claim type
> Each support takes one type, fixed by its kind. The types of a claim are the types of its supports, and they select the checks of the [claim assessment](claim-assessment.md):
> - a derivation is an `analytical` support;
> - a simulation of a model is a `numerical` support;
> - a measurement or an analysis of data is an `empirical` support, when the claim concerns the data alone;
> - a model that accounts for data, by a fit or a prediction, is an `explanatory` support.
>
> A claim supported in two of these ways takes both types. An explanatory claim must also receive the empirical checks when the data are analysed in the work before the model is fitted to them.

The reconstruction proceeds from the question to the contribution and the claims, and then to the doubts that the claims raise:

1. Read the whole work once before recording any judgment, following the main argument before the proofs ([reading passes for peer review](https://www.nature.com/articles/d41586-018-06991-0), [reading at several levels](https://ericrowland.github.io/papers/How_to_referee_a_math_paper.pdf)).
2. **Revision round:** start from the synopsis, the approach and the argument of the earlier round, and keep their identifiers. Apply the next steps only to the parts changed by the revision, and list under `dropped` each part removed by the revision.
3. Declare under `passages` of the source each passage cited by a later record, with its type and its label in the work, such as `3` for Equation (3).
4. State under `question` of the synopsis the question that the work addresses.
5. Record the approach of the authors to that question: the models, the protocols, the data, the fitting and the methods, each with its assumptions and specifications ([ADR 0005](../../adr/0005-approach-and-nomenclature.md)).
6. State under `contributions` the *claimed contribution*, the advance over prior work that the work presents ([summary of the contribution in context](https://ericrowland.github.io/papers/How_to_referee_a_math_paper.pdf)). The claimed contribution records the statement of the authors, whereas this statement is checked against prior work in the section *Contribution* of the [overall assessment](overall-assessment.md).
7. Name under `prior_work` the closest prior work cited by the authors for each part of the claimed contribution.
8. State under `main_claims` each main claim in the terms of the authors, with its stated conditions in its `statement`, and its passage.
9. Record each main claim as a claim of the argument graph, and each of its supports as a reasoning of the graph, such as a theorem, a simulation or a figure. Give each reasoning its `method`, as defined in the note *Claim type* above. Link the main claim of the synopsis to its claim under `claim`.
10. Record under `concerns` of the appraisal each doubt not yet checked against the work, with the passage that raises it and the status `open`.
11. Record under `coverage` of the appraisal each part of the work left outside the agreed scope, with the extent `not-examined`, for the report to the editors.

In the invented example, the synopsis states the main claim that the variance of an average falls without limit, and cites the passage that asserts it:

```yaml
main_claims:
  - id: variance-decreases-without-limit
    statement: The variance of the average is proportional to $1/N$, so a larger population reaches any precision.
    passage: unlimited-precision
```
