# Review of an Invented Manuscript

This example shows a complete evaluation, from the criteria to the outcome. The manuscript, its authors and its evaluator are invented. The two articles cited as evidence are real, and the evaluation relies on their abstracts alone.

The manuscript claims that averaging the responses of noisy neurons improves precision without limit. Its derivation neglects a sum that grows with the size of the population.

Read the files in this order:

1. [Manuscript](manuscript.md): the evaluated work
2. [Source](source.yml): the version under evaluation, with the passages cited
3. [Synopsis](synopsis.yml): the question, the contribution and the main claim, as the authors state them
4. [Approach](approach.yml): the model, the derivation and the simulation, as the authors describe them
5. [Criteria set](criteria-set.yml): the conditions that a work of this type can be required to satisfy
6. [Mandate](mandate.yml): the decision, the scope and the weight of each criterion
7. [Appraisal](appraisal.yml): the concerns, the questions, the findings, the criterion results and the outcome

## Where to find each case

| Case | Entry of the appraisal |
| --- | --- |
| A concern dismissed by its check | `independent-noise-in-simulations` |
| A question answered by the evaluator | `value-of-weak-correlation` |
| A question left to the authors | `definition-of-table-uncertainty` |
| A rebuttal of a claim, weighed against an opposite reason | `lower-bound-on-variance` |
| A confirmation | `simulations-match-exact-variance` |
| A finding that depends on a question to the authors | `undefined-sampling-error` |
| A criterion with grades | result of `code-availability` |
| A criterion that does not concern the work | result of `recoverable-parameters` |

The [journal records of the tests](../../tests/records/journal.yml) continue this evaluation over two rounds of peer review, with the changes requested, the answers sent and the revised version. No record states the argument of the authors step by step, because the synopsis is sufficient here.
