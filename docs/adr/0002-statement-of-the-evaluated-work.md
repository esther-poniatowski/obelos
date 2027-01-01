# ADR 0002: Statement of the Evaluated Work

**Status**: Accepted by the researcher and implemented on 2026-12-19, after the [second review](../audits/peer-review-schemas/second-review.md), the [third review](../audits/peer-review-schemas/third-review.md) and a [trial](../audits/peer-review-schemas/trial.md). [ADR 0005](0005-approach-and-nomenclature.md) later moved the approach to its own record. On 2026-12-31, each passage of the source received an optional `title` in the major `obelos:source@2`. A report prints that title for a passage without a source label. On the same date, the synopsis of major 2 began to admit a source of either major. The synopsis keeps the other fields of its major 1.

---

## Problem Statement

An evaluation reads the question, the approach, the claimed contributions and the main claims of a work. No record holds these statements. The [record model](../internals/record-model.md) planned a record named *reconstruction*, to link the argument of the authors. However, a proof or a counterexample is an argument without a question or a contribution.

**Questions to be addressed**:

1. Which record states the question, the approach, the contributions and the main claims?
2. Which content remains for the reconstruction?
3. How does a revised work avoid a copy of the unchanged statements?

---

## Decision Drivers

- **Separation of concerns**: the statements of the authors stay apart from the judgments of the evaluator, and the description of a work stays apart from the steps of an argument.
- **Reusability**: peer review and literature assessment read the same statements.
- **No duplication**: a revision restates only what changed.
- **Flexibility**: the record suits a grant application, a data set article or a proof.

---

## Considered Options

1. **Reconstruction**: the fields join the planned record, as optional parts.
2. **Logismos argument**: the argument record receives the fields.
3. **Source**: the record that identifies a version receives the fields.
4. **Appraisal**: the evaluation receives the fields, as in Geonexus.
5. **Synopsis**: a record named after the work states it in the terms of its authors, and links its main claims.

---

## Analysis of Options

| Option | Separation of concerns | Reusability | No duplication | Flexibility |
| --- | --- | --- | --- | --- |
| Reconstruction | medium: the name denotes any argument, whereas the fields describe a work | high | high | medium |
| Logismos argument | low: imposes the fields of a work on each proof | medium | high | low |
| Source | medium: joins bibliographic facts and a reading of the text | high | high | high |
| Appraisal | low: joins statements of the authors and judgments | medium: two evaluations of one work repeat the fields | low | high |
| Synopsis | high | high | high | high |

The options *Reconstruction* and *Synopsis* can hold the same fields. They differ by their name and by the object that the name promises. The option *Source* would be better if the fields required no interpretation by a reader.

---

## Conclusions

### Decision

**Chosen option**: synopsis, one per version of the work.

| Field | Content |
| --- | --- |
| `source` | the version described |
| `question` | the question that the work addresses, with its passage |
| `contributions` | named parts, each with its statement, its passage, and the closest prior work cited by the authors with the difference that they state |
| `main_claims` | the claims that the authors present as their main results, each with its passage, its Logismos claim, or both, and an optional statement |
| `dropped` | the named parts stated for an earlier version that the new version no longer holds |

The source of a revised work names the preceding version in its field `previous`, so the synopsis does not repeat this link. If an earlier version has a synopsis, the new one states only the parts that changed. A passage cited by an inherited part belongs to the version whose synopsis states the part. Every field other than `source` is optional.

The list `main_claims` requires no judgment from the evaluator. A claim that the evaluator finds decisive, but that the authors do not present as a main result, remains a claim of the Logismos argument.

### Final Answers

1. The synopsis states the question, the contributions and the main claims. The [approach](0005-approach-and-nomenclature.md) is a separate record.
2. No separate record remains for the reconstruction. Logismos holds the argument. The field `main_claims` gives the passage of each claim, and the coverage of the appraisal states the part of the argument reconstructed.
3. The field `previous` of the source leads from a revision to the unchanged statements.

---

## Implications

- **Target of a finding**: the field `argument_unit` of [ADR 0001](0001-citations-in-an-appraisal.md) is renamed `element`, and admits the named parts of a synopsis as well as the units of Logismos.
- **Reading**: a command must join the successive synopses to show the complete statement of a revised work.
- **Record model and tasks**: the synopsis replaces the planned reconstruction.
