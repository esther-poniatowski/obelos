# ADR 0001: Citation of Argument Units and Criteria

**Status**: Accepted and implemented on 2026-12-19. [ADR 0002](0002-statement-of-the-evaluated-work.md) renames the field `argument_unit` to `element`. On 2027-01-01, the command `check` was added to the implications "Resolution" and "Uniqueness rule", since it reports an address without a matching unit and applies the rule `unique-by`.

---

## Problem Statement

An appraisal names two kinds of unit that other records define: the units of the authors' argument and the criteria of the evaluation. Both citations were defective:

- The fields `claim` and `step` of a finding held an identifier without its record, so no tool could find the unit. The fields also refused identifiers that Logismos accepts, such as `Capacity_all`, and no field could cite a support.
- A mandate could select two criteria with the same identifier from two sets. The appraisal cites a criterion by its identifier alone, so the citation was ambiguous.

**Questions to be addressed**:

1. How does a finding cite a claim, a support or a step?
2. How does an appraisal cite a criterion without ambiguity?

---

## Decision Drivers

- **Reliability**: each citation leads to one unit of one record.
- **No duplication**: a finding repeats no information that another record holds.
- **Flexibility**: an argument can be divided among several Logismos records, and a step belongs to a derivation, not to an argument record.

---

## Considered Options

For the units of the argument:

1. **Third bare field**: a field `support` beside `claim` and `step`.
2. **One link in the appraisal**: the appraisal names one argument record, and each finding names a unit of this record.
3. **Address in the target**: each finding gives the record and the unit, as an Anagraphe target.

For the criteria:

1. **Full address in each finding**: the criteria set and the criterion.
2. **Unique identifiers in the mandate**: the mandate refuses a second criterion with the same identifier.

---

## Analysis of Options

| Option | Reliability | No duplication | Flexibility |
| --- | --- | --- | --- |
| Third bare field | low: no record is named | high | low |
| One link in the appraisal | high for one record | high | low: excludes derivations and divided arguments |
| Address in the target | high | medium: each finding repeats the identifier of the record | high |
| Full address of the criterion | high | low: the mandate already gives the set | high |
| Unique criterion identifiers | high | high | medium: two sets with the same name require a renamed criterion |

---

## Conclusions

### Final Answers

1. The target of a finding holds the field `element`, first named `argument_unit`, with the Logismos record under `id` and the claim, the support or the step under `unit`. The passage becomes optional when this field is present, because a control missing for one claim has no passage.
2. The mandate refuses two criteria with the same identifier, through the rule `unique-by` of Ekphrasis on the key `criterion.unit`.

---

## Implications

- **Resolution**: the form of an address is checked by the schema, and an address that names no unit of its record is reported by the command `check`.
- **Scope of the field**: since [ADR 0002](0002-statement-of-the-evaluated-work.md), an element can also be a named part of a synopsis, such as a contribution.
- **Uniqueness rule**: the rule `unique-by` is ignored by JSON Schema validators, and applied by Ekphrasis and by the command `check`.
