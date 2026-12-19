# Record Model

> [!IMPORTANT]
> The [schemas](../../src/obelos/data/schemas/) implement the source, the criteria set, the mandate and the appraisal. The reconstruction has no schema yet. No command validates a record yet.

Obelos owns the records that evaluate a work by another author against stated criteria, for a decision. A record belongs to Obelos when its content refers to an evaluated work, or defines the criteria of such evaluations.

| Record | Content |
| --- | --- |
| Source | the work, its exact version and its bibliographic key |
| Criteria set | the definitions of criteria that several evaluations can share |
| Mandate | the decision to inform, the scope, and the criteria selected for this decision |
| Reconstruction | the links to the argument of the authors, the passage behind each claim or step, and the extent covered |
| Appraisal | the evaluator, the parts examined, the passages cited, the concerns, the questions, the findings, the criterion results and the outcome |

## Identifiers and passages

Each record has an identifier in the `record-id` format of Anagraphe, such as `appraisal.sparse-coding-capacity`. Inside a record, every identifier is a descriptive name in lowercase words joined by hyphens, such as `undefined-error-bars`. A reference to another record is a logical target of Anagraphe, such as `{id: criteria.theoretical-work, unit: controlled-approximations}`.

A **passage** is an element of the source that the appraisal cites. The appraisal declares each passage once, in the list `passages`. Every target, container and item of evidence then cites the passage by its identifier. A passage has these fields:

- **Identifier:** the label that the evaluator gives to the element, which states its content, such as `choice-of-learning-rate`.
- **Type:** the kind of element, such as a paragraph, an equation or a figure.
- **Source label** (optional): the label that the source gives to the element, copied exactly, such as `"12"`, `"3.2"` or `"S4"`.
- **Container** (optional): the passage that encloses the element, such as the section around an unnumbered paragraph, or a supplement in which the source labels of the equations restart.
- **Quotation** (optional): the exact words of the source.

## Criteria

A **criterion** is a condition that an evaluated work satisfies or not. Its definition is separate from its use in one decision, because the same criterion can be required by one venue and secondary for another.

The **criteria set** defines each criterion with these fields:

- **Identifier:** a descriptive name, such as `controlled-approximations`.
- **Condition:** one sentence that is true of a work that satisfies the criterion. A topic such as "novelty" is not a condition, whereas "No earlier publication states the main result" is one.
- **Object:** the unit to which the condition applies, either the whole work or each claim. For a claim, the field can name the types of support concerned, such as analytical or empirical.
- **Test:** the examination that establishes whether the condition holds, such as the comparison of a result with a known limit.
- **Origin:** the guideline or the venue page that states the criterion, or the evaluator who wrote it.
- **Scale** (optional): the ordered grades of a criterion that admits degrees, each with its definition.

The **mandate** selects criteria and states their role in the decision:

- **Criterion:** the criteria set and the criterion in this set. The appraisal then names the criterion by its identifier alone.
- **Weight:** `required` when a failure is sufficient for a negative outcome, and `contributory` when the criterion is weighed with the others.
- **Minimum grade:** for a criterion with a scale, the lowest grade that satisfies the condition. When the decision sets no minimum, the appraisal records the grade alone.

### Criterion status

The criterion status states whether a criterion is satisfied:

| Value | Meaning |
| --- | --- |
| `met` | The work satisfies the criterion. |
| `not-met` | The work does not satisfy the criterion. |
| `undecided` | The evaluator examined the work, but the evidence does not settle the criterion. |
| `not-assessed` | The evaluator has not examined the criterion. |
| `not-applicable` | The criterion does not concern this work. |

## Content of an appraisal

A reading first raises concerns and questions. The examination of these points produces findings, and the findings support the result of each criterion.

### Concerns

A **concern** is a doubt that the evaluator records before checking it. Each concern records the target, the doubt and a status:

- `open`: the check remains to be done;
- `confirmed`: the check established a problem, recorded in the findings that the concern names;
- `dismissed`: the check removed the doubt, for a stated reason.

### Questions

A **question** asks for information that the evaluator lacks, and supposes no defect. Each question records the target, the text of the question, the person expected to answer (`evaluator` or `authors`), and a status, `open` or `answered`. An answered question states the answer with its evidence, and names any finding that follows. An answer can settle an undecided finding. The evaluator then changes the status of the finding and removes its link to the question.

### Findings

A **finding** is a checked judgment on one target under one criterion:

- **Identifier.**
- **Target:** a passage, and a claim or a step of the argument when a reconstruction exists. When no passage holds the point, such as a missing control, the target is the whole work.
- **Criterion** and **criterion status:** the status holds for this target alone, with the value `met`, `not-met` or `undecided`.
- **Reasons:** the justification of the status, described below.
- **Consequence:** the effect of the finding on the claims and on the decision. The field is optional for the status `met`.
- **Questions** (optional): for the status `undecided` alone, the questions whose answers would settle the criterion.

A finding with the status `met` confirms its target, and a finding with the status `not-met` objects to it. No other field repeats this distinction. The target shows how far an objection extends. An objection to a step removes the support that depends on this step. An objection to a claim states that the claim itself is false or too broad.

### Reasons

Each finding has at least one **reason**, with these fields:

- **Stance:** `for` when the reason indicates that the target satisfies the criterion, and `against` when the reason indicates the contrary.
- **Statement:** the reason in one sentence.
- **Evidence:** the passages, the other works, the evaluator's own checks or the replies of the authors on which the reason rests.
- **Reasoning** (optional): the detailed explanation from the evidence to the statement, with its equations.
- **Argument** (optional): a link to a Logismos record, when the steps of the reasoning must be checked or cited one by one, as in a new derivation or a counterexample.

A finding can hold reasons of both stances. A rebuttal of the authors' claim is then a reason `against`, and an independent confirmation is a reason `for`. When both stances are present, the field **weighing** explains why the status follows despite the opposite reasons.

### Criterion results

A **criterion result** gives the status of one criterion for the whole work, or its grade, and names the findings behind it. A result without a finding states its reason, as for the values `not-assessed` and `not-applicable`. A result `met` that coexists with a finding `not-met` also states its reason.

## Rules between records

- **The argument of the authors holds no judgment by the evaluator.** An objection or a counterexample belongs to the appraisal, or to a separate argument that a reason cites.
- **The reconstruction is optional.** A finding on an undefined symbol requires a passage alone.
- **Each version of a work is a separate source.** The findings on an earlier version therefore keep their targets after a revision.
- **A long record can be divided into several files.** The argument of the authors can have one file per chapter or per claim, and the findings of an appraisal can follow the same division. Each identifier names one object across the files of one record. The main file of an appraisal keeps the criterion results and the outcome. Each file declares the passages that it cites, and a passage cited in two files keeps the same identifier. Each part file names the main file under `part_of`, and the main file cites the findings of the parts under `part_findings`.

## Example

The [review of an invented manuscript](../../examples/pooling-of-correlated-noise/README.md) gives the complete records of one evaluation. The shorter example below shows the form of each record. Its work is also invented. The criteria set defines two criteria:

```yaml
criteria:
  - id: controlled-approximations
    condition: Each approximation has a stated small parameter, or is validated across the claimed regime.
    object: {unit: claim, support_types: [analytical]}
    test: Identify the small parameter of each approximation, and evaluate it at the boundaries of the claimed regime.
    origin: evaluator
  - id: code-availability
    condition: The code that produces the reported results is public.
    object: {unit: work}
    test: Open the repository cited by the work, and look for the script of each figure.
    origin: evaluator
```

The mandate requires the first criterion and weighs the second:

```yaml
criteria:
  - criterion: {id: criteria.theoretical-work, unit: controlled-approximations}
    weight: required
  - criterion: {id: criteria.theoretical-work, unit: code-availability}
    weight: contributory
```

The appraisal declares the passages, then records a concern confirmed by a finding, a question to the authors, and the two criterion results:

```yaml
passages:
  - {id: simulation-parameters, type: section, source_label: "3.2"}
  - {id: choice-of-network-size, type: paragraph, container: simulation-parameters}
  - {id: relative-size-of-neglected-term, type: equation, source_label: "12"}
  - {id: capacity-by-network-size, type: figure, source_label: "4"}

concerns:
  - id: validity-at-small-size
    target: {passage: choice-of-network-size}
    doubt: The neglected term may be large at the smallest network sizes.
    status: confirmed
    findings: [uncontrolled-error-at-small-size]

questions:
  - id: meaning-of-error-bars
    target: {passage: capacity-by-network-size}
    question: Do the error bars show the variability across networks or across trials?
    addressee: authors
    status: open

findings:
  - id: uncontrolled-error-at-small-size
    target: {passage: relative-size-of-neglected-term, claim: capacity-at-every-size}
    criterion: controlled-approximations
    criterion_status: not-met
    reasons:
      - stance: against
        statement: The neglected term reaches half of the leading term at the smallest size claimed.
        evidence:
          - passage: relative-size-of-neglected-term
        reasoning: >-
          The relative size of the neglected term is $1/(fN)$. At the coding level $f = 0.02$ and the
          size $N = 100$, the product $fN$ equals 2, so the ratio equals 0.5.
      - stance: for
        statement: The simulations agree with the theory at the largest size.
        evidence:
          - passage: capacity-by-network-size
    weighing: The agreement concerns the size 10000 alone, whereas the claim covers every size from 100.
    consequence: The derivation does not support the claim at the smallest sizes.

results:
  - criterion: controlled-approximations
    criterion_status: not-met
    findings: [uncontrolled-error-at-small-size]
  - criterion: code-availability
    criterion_status: not-assessed
    reason: The evaluator has not opened the repository yet.
```
