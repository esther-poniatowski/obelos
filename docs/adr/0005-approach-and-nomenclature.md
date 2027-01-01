# ADR 0005: Approach and Nomenclature

**Status**: Accepted by the researcher and implemented on 2026-12-19, after an adversarial review of a first set of fields and the [transcription of three studies](../../examples/published-studies/README.md). On 2026-12-31, the approach and the nomenclature of major 2 began to admit a source of either major. Both records keep the other fields of their major 1. On 2027-01-01, the passage of a component became one identifier or a list of distinct identifiers in the major `obelos:approach@3`. Thus, a component stated by two panels of one figure cites both. An appraisal of major 3 cannot cite a part of such an approach. On the same day, [ADR 0009](0009-admitted-majors-of-cited-records.md) let an appraisal of major 4 cite a part of every shipped approach.

---

## Problem Statement

The synopsis of [ADR 0002](0002-statement-of-the-evaluated-work.md) described each element of the approach by a label and a text. Reading notes on published studies hold more details:

- the variables and the equations of a model;
- the conditions of a task;
- the settings of a training procedure;
- the sample of a data set;
- the steps of an analysis.

A single text does not show the absence of one of these details. The notes also record the terms and the symbols of the authors, because the evaluator can use other ones.

**Questions to be addressed**:

1. Which record holds the components of the approach?
2. Which fields describe each type of component?
3. Which record holds the terms and the symbols of the authors?

---

## Decision Drivers

- **Expressivity**: the record holds every detail of the approach that reading notes contain.
- **Relevance of the fields**: a form shows only the fields that apply to the component described.
- **Separation of concerns**: the statements of the authors stay apart from the judgments and the vocabulary of the evaluator.
- **Flexibility**: the fields suit theoretical, computational, experimental and documentary work.
- **No duplication**: a revision restates only the changed parts.

---

## Considered Options

For the approach:

1. **Text in the synopsis**: each element keeps a label and a description.
2. **Common fields**: each element has a type, and all types share the same optional fields.
3. **One record with a list per type**: the models, the protocols, the fitting procedures, the data sets and the methods each have their own fields.
4. **One record per component**: each component is a separate file with its own schema.

For the terms and the symbols:

1. **Onomasia**: the terms of the authors join the terminology of the evaluator.
2. **Synopsis**: two lists join the statement of the work.
3. **Nomenclature**: a separate record holds the meanings that the authors give.

---

## Analysis of Options

| Option for the approach | Expressivity | Relevance of the fields | Flexibility | No duplication |
| --- | --- | --- | --- | --- |
| Text in the synopsis | low: a missing detail is not visible | high | high | high |
| Common fields | medium | low: a data set shows steps and inputs | high | high |
| One record with a list per type | high | high | high | high |
| One record per component | high | high | high | low: each file repeats the source |

The option *Text in the synopsis* would be better for an evaluation that never examines the approach. Such an evaluation omits the record, which is optional.

| Option for the vocabulary | Separation of concerns | Flexibility |
| --- | --- | --- |
| Onomasia | low: two authors can give opposite meanings to one term, whereas a terminology fixes one usage | medium |
| Synopsis | high | medium: the synopsis of a short evaluation receives two long lists |
| Nomenclature | high | high |

---

## Conclusions

### Decision

**Chosen options**: an approach with one list per type of component, and a separate nomenclature. The synopsis loses its field `approach`.

Every component has an identifier and a description. These optional fields are common to all types: the purpose, the other components used, the citation of a reused component, the specifications, the assumptions, the justification and the passage. Each type adds its own fields:

| Type | Object | Fields of the type |
| --- | --- | --- |
| Model | an object constructed to stand for a system, to compute a result or to predict data | variables with their role, equations |
| Protocol | the conditions imposed on a model or on an observed system | inputs, variables with their levels, response, feedback, sequence of events |
| Fitting procedure | the adjustment of the parameters of a model | objective, algorithm, initialization, parameters |
| Data set | the observations collected or reused | observed system or subjects, sample, sessions, measurements, selection |
| Method | an operation that produces a result from the other components | equations, steps, output, baselines |

A **specification** gives a detail that no other field holds, with the value chosen, the values explored, or both. The word `unstated` as a value records that the source gives none.

The nomenclature holds one entry per meaning. Each entry states a definition and the forms that the authors use, each with the part of the work where it applies. Therefore, two notations of one quantity are two forms of one entry, and one symbol with two meanings appears in two entries. The optional field `correspondence` gives the expression of the evaluator and its relation to the meaning of the authors. No other field of the record states the usage of the evaluator.

Each version of a work has at most one approach and one nomenclature. As for the synopsis, the record of a later version states only the changed parts, and lists the removed parts under `dropped`.

### Evidence

A first set of fields, proposed without a transcription, lost contents of the studies on which it was tested. The fields above result from a test on seven studies for the models, the protocols and the fitting procedures, and on six studies with recordings for the data. Finally, three studies were transcribed completely, with 74 components: a mathematical analysis, a study of trained networks, and an analysis of neural recordings. Each specific field serves at least one of them.

### Final Answers

1. A separate record, the approach, holds the components.
2. Each type has its own fields, beside the common ones.
3. A separate record, the nomenclature, holds the terms and the symbols. Onomasia keeps the terminology of the evaluator.

---

## Implications

- **Target of a finding**: a finding can cite a component, an assumption, a term or a symbol as its element. A consequence still weakens claims and contributions alone.
- **Rules between records**: `obelos check` verifies the components used, the uniqueness of the names in a record, the passages, the single record per version and the dropped parts.
- **Derivations**: a method states the result and the assumptions of a derivation. Its steps belong to Logismos, and no field links a method to the derivation yet.
- **Results**: the approach holds no result of the study. The main claims of the synopsis state them.
