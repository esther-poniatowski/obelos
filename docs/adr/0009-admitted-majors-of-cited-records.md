# ADR 0009: Admitted Majors of Cited Records

**Status**: Accepted by the researcher on 2027-01-01. The majors `obelos:appraisal@4`, `obelos:round@4` and `obelos:report-document@2` apply the decision.

---

## Problem Statement

Each field that cites another record lists the admitted contracts under the keyword `x-target-contract` of Anagraphe. Before this decision, each field of Obelos named every admitted major of a type of Obelos, such as `obelos:approach@1`. The major `obelos:approach@3` lets a component cite a list of passages, as [ADR 0005](0005-approach-and-nomenclature.md) records. However, the field of `obelos:appraisal@3` that cites a part of an approach admits the majors 1 and 2 only. Therefore, an appraisal of major 3 cannot cite a part of an approach of major 3. The same gap follows each new major of a cited type. The appraisal must take a new major to admit the new major of the approach. The round cites the findings of the appraisal, so it must also take a new major. The report document cites both, so it takes a new major too.

**Questions to be addressed**:

1. Which majors of a cited record type of Obelos does a field of Obelos admit?
2. Which majors of the citing types follow the answer?

---

## Decision Drivers

- **Decoupling**: a new major of a cited type requires no new major of a citing type, as long as the fields that the citing type reads stay unchanged.
- **Robustness**: no reader receives a record whose shape it does not handle. Obelos, Anagraphe and Ekphrasis also agree on the contracts that each field admits.
- **Separation of concerns**: the type that changes its shape decides when a citing field admits the new major.
- **Usability**: an appraisal can cite a part of every shipped approach, and the pickers of a form still filter the targets by type.
- **Testability**: a test detects a latest major that does not admit the latest major of a type that it cites.

---

## Considered Options

1. **Pinned majors**: the new majors of the appraisal, the round and the report document name each admitted major, as before.
2. **Types without a major**: the same new majors name each record type of Obelos without a major, such as `obelos:approach`. The entries of Logismos keep their form.
3. **Interface contracts**: each cited type declares an interface contract that holds only the fields that its citers read, such as `obelos:approach-units@1`. Each major of the type declares the interface under the keyword `x-implements` of Anagraphe, and each citing field names the interface.
4. **Checks in code**: the citing fields list no admitted contract, and the code of Obelos checks the type of each target.
5. **Status quo**: no new major. An approach cited by an appraisal stays at major 1 or 2.

A fact excludes each of four further routes:

- `obelos:approach@3` cannot declare that it implements `obelos:approach@2`: a component whose passage is a list is not valid under the major 2.
- A shared list in a common schema file keeps the chain of majors: a published schema file is immutable, so a new list still takes a new major of each citing schema.
- If Obelos read a pinned entry as admitting the later majors, its function `admits` would disagree with Anagraphe and Ekphrasis on the same schema.
- If Obelos withdrew `obelos:approach@3`, a component could no longer cite the list of passages that the researcher chose.

---

## Analysis of Options

### Individual Assessment

Three facts decide the robustness of each option:

- The command `obelos check` rejects a record of Obelos whose major Obelos does not ship, before it resolves any address. Therefore, inside Obelos, an entry without a major admits the shipped majors only.
- No reader outside Obelos reads the fields of a cited record of Obelos. Metaplasmos reads the report document that Obelos resolved. Ekphrasis reads only the generic fields of a target, and Anagraphe reads its identity and its units.
- The [targets guide](https://github.com/esther-poniatowski/anagraphe/blob/11f93a8/docs/guide/targets.md) of Anagraphe states: "A field whose tool reads the fields of the target record should therefore pin the version." The [decision 0006](https://github.com/esther-poniatowski/anagraphe/blob/11f93a8/docs/adr/0006-logical-targets.md) of Anagraphe rejects one exact contract per field, because "each new version of the target contract forces a new version of every citing contract".

1. **Pinned majors**
* Pros:
  - Robustness: each listed major existed when the citing schema was published, so its shape was known.
* Cons:
  - Decoupling: each new major of a cited type takes a new major of the appraisal, the round and the report document again.
  - Separation of concerns: the citing schema fixes the admitted majors of another type.

2. **Types without a major**
* Pros:
  - Decoupling: a new major of a cited type of Obelos takes no new major of a citing type.
  - Separation of concerns: the shipped majors of the cited type form the admitted set.
  - Usability: an appraisal cites a part of every shipped approach.
* Cons:
  - Robustness: Anagraphe and Ekphrasis admit any major that a record names. Only `obelos check` limits the set to the shipped majors.
  - Testability: a list no longer records the pairs that Obelos has read, so a test of closure replaces the list.

3. **Interface contracts**
* Pros:
  - Decoupling: a citing type takes a new major only when the interface changes.
  - Robustness: the interface states the fields that the citers read.
* Cons:
  - Cost: about five interface schemas and support of the keyword `x-implements` in Obelos. Kleisis cannot yet register an interface.

4. **Checks in code**
* Cons:
  - Robustness: Anagraphe and Ekphrasis lose the contract check of each field.
  - Usability: the pickers of a form lose their filter by type.

5. **Status quo**
* Cons:
  - Usability: an appraisal cannot cite a part of an approach that cites a list of passages.
  - Decoupling: the gap recurs at each new major of a cited type.

### Summary: Comparison by Criteria

- **Decoupling**
  - **Pinned majors**: LOW (new citing majors at each cited major)
  - **Types without a major**: HIGH (no new citing major)
  - **Interface contracts**: HIGH (new citing major only at an interface change)
  - **Checks in code**: HIGH (no list)
  - **Status quo**: LOW (gap at each cited major)
- **Robustness**
  - **Pinned majors**: HIGH (read pairs listed)
  - **Types without a major**: MEDIUM (shipped majors enforced by Obelos only)
  - **Interface contracts**: HIGH (read fields stated)
  - **Checks in code**: LOW (no contract check outside Obelos)
  - **Status quo**: HIGH (read pairs listed)
- **Separation of concerns**
  - **Pinned majors**: LOW (citing schema owns the set)
  - **Types without a major**: HIGH (cited type owns the set)
  - **Interface contracts**: HIGH (interface owns the set)
  - **Checks in code**: MEDIUM (code owns the set)
  - **Status quo**: LOW (citing schema owns the set)
- **Usability**
  - **Pinned majors**: MEDIUM (gap until the next citing major)
  - **Types without a major**: HIGH (every shipped major)
  - **Interface contracts**: HIGH (every implementing major)
  - **Checks in code**: LOW (no filter in a picker)
  - **Status quo**: LOW (no list of passages in a review)
- **Testability**
  - **Pinned majors**: HIGH (listed pairs)
  - **Types without a major**: MEDIUM (test of closure)
  - **Interface contracts**: HIGH (stated fields)
  - **Checks in code**: MEDIUM (tests of the code)
  - **Status quo**: HIGH (listed pairs)

---

## Conclusions

### Decision

**Chosen option**: Types without a major

**Justification**: Obelos alone reads the fields of its cited records, and it ships every major of each type. Hence, an entry without a major admits exactly the majors that its reader handles. The targets guide of Anagraphe recommends a pinned major when a tool reads the fields of the target. Obelos is that tool, but it ships every major of the target, so this decision names no major. A pinned major would restore the chain of majors that decision 0006 of Anagraphe rejects.

**Discarded options**:

- **Pinned majors**: each new major of a cited type repeats the three new majors of this decision.
- **Interface contracts**: no reader outside Obelos needs a stated guarantee on the fields of a cited record, and Kleisis cannot yet register an interface.
- **Checks in code**: the vault loses the contract check of Anagraphe, and the forms lose their filter by type.
- **Status quo**: an appraisal cannot cite a part of an approach that cites a list of passages.

### Final Answers

1. A field of Obelos names each cited record type of Obelos without a major, such as `obelos:approach`, and admits every major that Obelos ships. The entries of another namespace, such as Logismos, keep their form.
2. The majors `obelos:appraisal@4`, `obelos:round@4` and `obelos:report-document@2` follow the answer, and so does every later major of a type of Obelos. The majors published earlier keep their pinned lists, since a published schema is immutable.

---

## Implications

- **Test of closure**: the [schema tests](../../tests/test_obelos/test_schemas.py) check that the latest major of each citing type admits the latest major of each cited type, and follow each `$ref` from one schema file to another. The same tests check that each latest major published after this decision names each type of Obelos without a major.
- **Earlier majors**: the latest majors below were published before this decision and keep their pinned lists. The next major of each type names each cited type without a major.
  - the records that describe a work: `obelos:approach@3`, `obelos:nomenclature@2`, `obelos:source@2` and `obelos:synopsis@2`;
  - the record that sets the terms of an appraisal: `obelos:mandate@1`;
  - the records that frame a peer review: `obelos:assignment@1` and `obelos:venue@1`.

  The criteria set cites no record, so its major 1 holds no list.
- **Changed fields**: a new major that changes a field read by a citing type requires a change of the code of Obelos that reads the field, in the release that ships the new major.
- **Report document**: Metaplasmos selects a template by the exact contract of the record. Therefore, a specification file keyed on `obelos:report-document@1` needs a key under `obelos:report-document@2`, as the [CLI reference](../guide/cli-reference.md) shows.
- **Revision**: interface contracts become the better option once a tool outside Obelos reads the fields of a cited record of Obelos. Then, interface contracts can be added over the present entries.

---

## See Also

### Related Decisions

- [ADR 0005](0005-approach-and-nomenclature.md): Relates to, since its major 3 of the approach raised the question.
- [Decision 0006 of Anagraphe](https://github.com/esther-poniatowski/anagraphe/blob/11f93a8/docs/adr/0006-logical-targets.md): Relates to, since it defines the keyword `x-target-contract` and rejects one exact contract per field.

### References and Resources

- [Targets guide of Anagraphe](https://github.com/esther-poniatowski/anagraphe/blob/11f93a8/docs/guide/targets.md): the grammar of an entry and the pinning guidance from which this decision departs.
