# Record Model

> [!IMPORTANT]
> The [schemas](../../src/obelos/data/schemas/) implement every record below. The command [`obelos check`](../guide/usage.md) applies the schemas and the rules between records.

> [!IMPORTANT] Names of the fields
> The names of the peer-review records follow the terms of the sources that the [vocabulary of peer review](../references/peer-review-vocabulary.md) cites. A new or renamed field starts from that record, and the record keeps each source read, with its date.

> [!IMPORTANT] Text of several paragraphs
> A field of several paragraphs, such as a reasoning or a change, holds Markdown, with its lists, quotations and displayed equations. In YAML, such a text takes a literal block (`|`), because a folded block (`>-`) joins the lines of a list into one line. A field of one line, such as the statement of a reason, holds no block.

> [!IMPORTANT] Citations of findings and works
> A text cites a finding with an empty link, such as `[](#unsupported-bridge)`. The target `#name` names a finding of the appraisal, in its main file or in a part file, and the target `record#name` names a finding of another appraisal file, such as an earlier appraisal. A report document replaces each citation by the printed reference of the comment that presents the finding, such as M1. A text cites another work given as evidence with the target `#work:name`, where `name` is the identifier of the work in the appraisal. The report document replaces that citation by the citation of the work and its location, and prints no separate reference to a work that the statement or the reasoning of its reason cites. When a YAML value opens with a citation, the value takes quotes or a block, because YAML reads a leading `[` as the start of a list.

Obelos owns the records that evaluate a work by another author against stated criteria, for a decision. A record belongs to Obelos when its content refers to an evaluated work, or defines the criteria of such evaluations.

| Record | Content |
| --- | --- |
| Source | the work, its exact version, the preceding version, its bibliographic key and the passages cited |
| Synopsis | the question, the contributions and the main claims, as the authors state them |
| Approach | the models, the protocols, the fitting procedures, the data and the methods, as the authors describe them |
| Nomenclature | the terms and the symbols of the work, with the meanings that its authors give to them |
| Criteria set | the definitions of criteria that several evaluations can share |
| Mandate | the decision to inform, the scope, and the criteria selected for this decision |
| Appraisal | the evaluator, the parts examined, the concerns, the questions, the findings, the criterion results, the outcome, and the status of the points left open by an earlier appraisal |

The records of a [peer review](#peer-review) extend these shared records. The shared records never refer to them.

## Identifiers and passages

Each record has an identifier in the `record-id` format of Anagraphe, such as `appraisal.sparse-coding-capacity`. Inside a record, every identifier is a descriptive name in lowercase words joined by hyphens, such as `undefined-error-bars`. A reference to another record is a logical target of Anagraphe, such as `{id: criteria.theoretical-work, unit: controlled-approximations}`.

Each record names its format and the major of that format under `_schema`, such as `obelos:appraisal@5`. Every change of a published schema takes a new major, and Obelos reads the records of each major. This page describes the latest majors: `obelos:appraisal@5`, `obelos:round@5`, `obelos:source@3`, `obelos:synopsis@3`, `obelos:approach@4` and `obelos:nomenclature@3`. The synopsis and the nomenclature differ from their major 1 only in that they admit a source of either major. The major 3 of the approach differs from its major 1 in two points only. First, the major 3 admits a source of either major. Second, each of its components can cite a list of distinct passages. The appraisal of major 4 and the round of major 4 differ from their major 3 only in the contracts that their fields admit. Each of their fields names a cited record type of Obelos without a major, as in `obelos:approach`. Such a field admits every shipped major of that type, as [ADR 0009](../adr/0009-admitted-majors-of-cited-records.md) decides. Each latest major writes its titles and descriptions in lowercase without a final period, gives a field a title only where the [design principles](design-principles.md) require one, and names each cited record type of Obelos without a major.

A **passage** is an element of the source that another record cites. The source declares each passage once, in the list `passages`. The records that describe or evaluate a work each name one source, so they cite a passage by its identifier alone. A passage has these fields:

- **Identifier:** a descriptive name of the element, which states its content, such as `choice-of-learning-rate`.
- **Title** (optional): the content of the element in words, such as "Choice of the learning rate". A report prints the title of a passage that has no source label, and the identifier in words without a title. The identifier cannot hold capitals, punctuation or a hyphen inside a word, so the title holds them.
- **Type:** the kind of element, such as a paragraph, an equation or a figure.
- **Source label** (optional): the label that the source gives to the element, copied exactly, such as `"12"`, `"3.2"` or `"S4"`.
- **Container** (optional): the passage that encloses the element, such as the section around an unnumbered paragraph, or a supplement in which the source labels of the equations restart.
- **Quotation** (optional): the exact words of the source.

## Synopsis

The **synopsis** states one version of a work in the terms of its authors: the question, the contributions and the main claims. Each part has an identifier, so a finding can cite it. The main claims are those that the authors present as their main results. The synopsis therefore holds no judgment by the evaluator.

A synopsis is optional, and each version has at most one. If an earlier version has a synopsis, the new one states only the parts that changed, and lists under `dropped` the parts that the work no longer holds.

## Approach

The **approach** describes the components on which the results of a work rest, in five lists:

- **Models:** the objects constructed to stand for a system, to compute a result or to predict data, with their variables and their equations.
- **Protocols:** the conditions imposed on a model or on an observed system, such as a task, a treatment or a training set.
- **Fitting:** the procedures that adjust the parameters of a model, such as the training of a network.
- **Data:** the observations, with the observed system or subjects, the sample, the sessions, the measurements and the selection.
- **Methods:** the operations that produce a result from the other components, with their steps, their output and their baselines.

A component names the other components on which it relies under `uses`. A **specification** states a detail that no other field holds, with the value chosen, the values explored, or both. The word `unstated` records that the source gives no value. Each assumption has its own identifier, so a finding can cite it. A component can name under `passage` the passage that states it, or a list of the distinct passages that state it, for example two panels of one figure.

A component that varies another one states only the difference. For example, a comparison of three initializations uses the main training procedure and states the initialization alone.

## Nomenclature

The **nomenclature** states the vocabulary of a work in two lists, the terms and the symbols, with one entry per meaning. An entry gives the definition and each form that the authors use, with its scope when the usage changes within the work. The optional field `correspondence` gives the expression that the evaluator uses for a related meaning, and compares the two meanings: `same`, `narrower`, `broader` or `different`.

The approach and the nomenclature are optional, and follow a work across versions as the synopsis does. [ADR 0005](../adr/0005-approach-and-nomenclature.md) defines their fields.

## Criteria

A **criterion** is a condition that an evaluated work satisfies or not. Its definition is separate from its use in one decision, because the same criterion can be required by one venue and secondary for another.

The **criteria set** defines each criterion with these fields:

- **Identifier:** a descriptive name, such as `controlled-approximations`.
- **Condition:** one sentence that is true of a work that satisfies the criterion. A topic such as "novelty" is not a condition, whereas "No earlier publication states the main result" is one.
- **Object:** the unit to which the condition applies, either the whole work or each claim. For a claim, the field can name the types of support concerned, such as analytical or empirical.
- **Prior work** (optional): the key `cites_prior_work: true` requires each finding that the criterion is not met to cite another work among its reasons against the target. A criterion of novelty sets it, because only an earlier work shows that a result is not new.
- **Test:** the examination that establishes whether the condition holds, such as the comparison of a result with a known limit.
- **Origin:** the guideline or the venue page that states the criterion, the evaluator who wrote it, or `obelos` for a criterion that Obelos states from refereeing practice without a cited guideline.
- **Scale** (optional): the ordered grades of a criterion that admits degrees, each with its definition, the label given by the origin of the criterion, or both.

Obelos ships two criteria sets that every mandate can cite: the [checks of a claim by the type of its supports](../../src/obelos/data/criteria/claim-checks.yml) and the [scales of strength of support and significance of findings](../../src/obelos/data/criteria/assessment-scales.yml). [ADR 0007](../adr/0007-review-guide-and-shipped-criteria.md) states how `obelos check` reads them, and how another repository cites them under `repository: obelos`.

The **mandate** selects criteria and states their role in the decision:

- **Criterion:** the criteria set and the criterion in this set. The appraisal then names the criterion by its identifier alone. Therefore, a mandate cannot select two criteria with the same identifier, even from different sets.
- **Weight:** `required` when a failure is sufficient for a negative outcome, and `contributory` when the criterion is weighed with the others.
- **Threshold:** for a criterion with a scale, the lowest grade that satisfies the condition. When the decision sets no threshold, the appraisal records the grade alone. A result `met` with a grade below the threshold, or `not-met` with a grade at or above it, is a defect.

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

The field **coverage** states the extent of the examination, `examined`, `partly-examined` or `not-examined`, for the whole work and for each part that differs.

A reading first raises concerns and questions. The examination of these points produces findings, and the findings support the result of each criterion.

### Concerns

A **concern** is a doubt that the evaluator records before checking it. Each concern records the target, the doubt and a status:

- `open`: the check remains to be done;
- `confirmed`: the check established a problem, recorded in the findings that the concern names;
- `dismissed`: the check removed the doubt, for a stated reason.

### Questions

A **question** asks for information that the evaluator lacks, and supposes no defect. Each question records a title, the target and the text of the question. The question also records the person expected to answer (`evaluator` or `authors`) and a status, `open` or `answered`. An answered question states the answer with its evidence, and names any finding that follows. An answer can settle an undecided finding. The evaluator then changes the status of the finding and removes its link to the question.

### Findings

A **finding** is a checked judgment on one target under one criterion:

- **Identifier.**
- **Title:** the subject of the finding in words, such as *Uncontrolled error at small network sizes*. A report prints the title as the label of the finding, followed by the location. The reasons explain the defect that the title names, and do not restate it. The identifier stays fixed when the title changes.
- **Target:** a passage, one or more claims, an element or the whole work. A passage can accompany the claims or the element.
- **Claims** (in `obelos:appraisal@2`): use one entry under `target.claims` for each claim that the judgment concerns. Each entry holds a `claim` address, such as `{id: argument.capacity.claims, unit: bound}`. A finding on the relation between two claims has one judgment and two entries.
- **Element** (optional, inside the target): a named part of the synopsis, the approach or the nomenclature, or a claim, a reasoning, a support, a proof assumption or a step of the Logismos record that holds the argument of the authors. The link gives the record and the unit, such as `{id: argument.capacity, unit: support-mean-field}`.
- **Premise** (optional, inside the target). When the element names a graph reasoning, this address selects a premise used in that reasoning. For example, `element: {id: argument.capacity, unit: bound}` and `premise: {id: argument.capacity, unit: independence}` locate the use of independence in the inference of the bound. A finding on independence itself cites that claim alone.
- **Criterion** and **criterion status:** the status holds for this target alone, with the value `met`, `not-met` or `undecided`.
- **Reasons:** the justification of the status, described below.
- **Consequence:** the effect of the finding, absent for the status `met`. The field `statement` describes the effect on the claims and on the decision. The field `affected` lists the claims that lose at least one support, and the contributions that lose their novelty or their value. An empty list states that the finding affects none. The majors 1 and 2 of the appraisal name this list `weakened`.
- **Questions** (optional): for the status `undecided` alone, the questions whose answers would settle the criterion.

A finding with the status `met` confirms its target, and a finding with the status `not-met` objects to it. No other field repeats this distinction. The target shows how far an objection extends. An objection to a step removes the support that depends on this step. An objection to a support states that this support does not establish its claim, whereas the other supports of the claim can still establish it. An objection to a claim states that the claim itself is false or too broad.

The round selects the argument, and the argument names its claim set. The checker `obelos.support_links.finding_context` limits each claim selector to the claim sets of the selected arguments. Each entry links to the reasonings that support its claim. A missing graph produces a diagnostic at the affected reference.

Register `finding_context` as an instance checker for `obelos:appraisal@2` in Ekphrasis 0.16.0 or later. The function `support_links` supplies links alone. Both read the folder of the open file by default. For a divided review, pass `review_root` as the absolute review folder or a collection path relative to an ancestor of the open file. For example, `peer-reviews` includes the graphs and parts under that folder.

For a finding with status `not-met`, the target names the claims under examination.
To trace a rejection, set `rejected` to the address of a premise in the claim set
or a reasoning in the argument graph. The round selects the graph. A premise
rejection affects every use of that premise in the selected graphs. A reasoning
rejection affects only that reasoning and its dependents. For an objection to the
exposition alone, omit `rejected`. The form still links the supporting reasonings.

Set `configuration` to the path of the Anagraphe configuration relative to the vault
root. Logismos reports the blocked, available and unresolved supports. Obelos links
the affected reasonings and the surviving inputs to blocked combinations. The
report leaves the finding and its consequences as recorded.

### Reasons

Each finding has at least one **reason**, with these fields:

- **Stance:** `for` when the reason indicates that the target satisfies the criterion, and `against` when the reason indicates the contrary.
- **Statement:** the reason in one sentence.
- **Evidence:** the passages, the other works, the evaluator's own checks or the replies of the authors on which the reason rests.
- **Reasoning** (optional): the detailed explanation from the evidence to the statement, with its equations.
- **Argument** (optional): a link to a Logismos record, when the steps of the reasoning must be checked or cited one by one, as in a new derivation or a counterexample.

A finding can hold reasons of both stances. A rebuttal of the authors' claim is then a reason `against`, and an independent confirmation is a reason `for`. When both stances are present, the field **weighing** explains why the status follows despite the opposite reasons.

### Criterion results

A **criterion result** gives the status of one criterion for the whole work, or its grade, and names the findings behind it. A result without a finding states its reason, as for the values `not-assessed` and `not-applicable`. A result cites each open finding under its criterion. A result `met` that cites such a finding also states its reason.

### Overview

The **overview** gives the judgment of the evaluator on each main claim or contribution of the synopsis, or on the whole work, such as its exposition. Each entry states which parts of its target hold and which fail, and names its key findings, under `findings` for the findings of the main file and under `linked_findings` for those of part files and earlier appraisals. Without key findings, a report cites the open findings that affect the target. When an entry carries a title, a report prints the title as the label of the entry, in place of its target. The overview belongs to the main file, beside the criterion results and the outcome, whereas part files hold findings only.

### Follow-up of an earlier appraisal

An appraisal of a later version, or of the same version after a reply, names the earlier appraisal under `previous`. The field `follow_up` then gives a status to each point left open: each finding `not-met` or `undecided`, each question without an answer, and each concern not yet checked. An entry names its point by an address under `point`, and the earlier appraisal declares the type of the point. [ADR 0004](../adr/0004-appraisal-across-versions.md) defines the statuses. A comment by another evaluator can receive a status as well. An entry can give the `passage` of the present source that holds a point still open, since the numbering of the earlier passage can differ. Its reason can rest on `evidence`, such as a reply of the authors, which names the `document` that holds it and the `location` of the statement in that document.

## Rules between records

- **The argument of the authors holds no judgment by the evaluator.** An objection or a counterexample belongs to the appraisal, or to a separate argument that a reason cites.
- **The synopsis, the approach, the nomenclature and the argument of the authors are optional.** A finding on an undefined symbol requires a passage alone.
- **Each version of a work is a separate source.** The new source names the preceding one under `previous`, and the findings on an earlier version keep their targets after a revision.
- **A long record can be divided into several files.** The argument of the authors can have one file per chapter or per claim, and the findings of an appraisal can follow the same division. Each identifier names one object across the files of one record. The main file of an appraisal keeps the criterion results and the outcome. Each part file names the main file under `part_of`, and the main file cites the findings of the parts under `linked_findings`.

## Peer review

Three records describe a review requested by a journal, a conference or a funding agency:

| Record | Content |
| --- | --- |
| Venue | the acts that the reviewer may perform, the instructions on earlier reviews, and the report form |
| Assignment | the venue, the submission, and the expertise and the competing interests of the reviewer |
| Round | the appraisal made for this round, the requests of the venue, the changes asked of the authors, and the answers to the report form |

The evaluator gives each change that removes a defect a role, `blocking` or `non-blocking`, and the severity of the defect follows from this role. These records hold only what the reviewer judges, requests or must do. [ADR 0003](../adr/0003-peer-review-records.md) defines the fields, the severity and the checks before the submission.

The round also describes how the report reaches the venue. Its documents, such as an assessment typeset as a PDF, list their sections in order. Each section selects its content, such as the overview, the findings of some severities, the optional additions or the changes that cite references, and groups its findings by themes that the evaluator names or by the claims that they affect. By default, a section numbers each of its open findings. With `numbering: groups`, the section numbers its groups instead, and each group forms one comment. A theme can hold a `text`, which the report prints after the heading of the theme, and `change_labels: omitted`, under which each change continues the text of its finding without a label. A section of findings or questions with `locations: omitted` prints each title without the location of its target. A change can hold a `title`, which the report prints in bold before the change. A change that asks again for a change of an earlier round of the assignment names that change under `repeats` in place of its text, and the report prints the text of the earlier change. A comment of the form that asks one question or requests one change can omit its text, which is then the text of that question or change. An answer uploads each document as a file, in a field of the form that receives files, and the messages exchanged outside the form are listed under `correspondence`. [ADR 0006](../adr/0006-report-documents-and-overview.md) defines these fields and the effect of a finding on the claims beside its severity.

## Example

The [review of an invented manuscript](../../examples/pooling-of-correlated-noise/README.md) gives the complete records of one evaluation, the [published studies](../../examples/published-studies/README.md) give complete approaches and nomenclatures, and the [test records](../../tests/records/) hold six other situations. The shorter example below shows the main records. Its work is also invented. The source declares the passages:

```yaml
passages:
  - {id: simulation-parameters, type: section, source_label: "3.2"}
  - {id: choice-of-network-size, type: paragraph, container: simulation-parameters}
  - {id: relative-size-of-neglected-term, type: equation, source_label: "12"}
  - {id: capacity-by-network-size, type: figure, source_label: "4"}
```

The criteria set defines two criteria:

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

The appraisal records a concern confirmed by a finding, a question to the authors, and the two criterion results:

```yaml
concerns:
  - id: validity-at-small-size
    target: {passage: choice-of-network-size}
    doubt: The neglected term may be large at the smallest network sizes.
    status: confirmed
    findings: [uncontrolled-error-at-small-size]

questions:
  - id: meaning-of-error-bars
    title: Variability shown by the error bars
    target: {passage: capacity-by-network-size}
    question: Do the error bars show the variability across networks or across trials?
    addressee: authors
    status: open

findings:
  - id: uncontrolled-error-at-small-size
    title: Uncontrolled error at small network sizes
    target:
      passage: relative-size-of-neglected-term
      element: {id: argument.capacity, unit: support-mean-field}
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
    consequence:
      statement: The derivation does not support the claim at the smallest sizes.
      affected:
        - element: {id: argument.capacity, unit: capacity-at-every-size}

criterion_results:
  - criterion: controlled-approximations
    criterion_status: not-met
    findings: [uncontrolled-error-at-small-size]
  - criterion: code-availability
    criterion_status: not-assessed
    reason: The evaluator has not opened the repository yet.
```
