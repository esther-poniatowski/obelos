# ADR 0007: Review Guide and Shipped Criteria

**Status**: Accepted by the researcher on 2026-12-29, and implemented within version 1 of the formats, which no consumer holds a record of.

---

## Problem Statement

The records of Obelos fix the content of a review, but not the method behind each entry: the checks of a claim, the role of a change, the choice of a recommendation. A workspace of the author held this method as notes, together with a table of checks by claim type. The method serves every user of Obelos, and the table lists conditions with a test and a source, which is the form of a criterion. Each user who copies the table into a criteria set creates a copy that drifts from the others.

**Questions to be addressed**:

1. Where does the method of a review belong?
2. How does a mandate cite a criteria set that Obelos ships?

---

## Decision Drivers

- **No duplication**: each check and each rule of judgment has one copy, and the records of a user cite it.
- **Usability**: a mandate cites a shipped criterion by its identifier, without an internal path of the package.
- **Reliability**: the version of a shipped set follows the version of Obelos pinned by a workspace, and two different copies of one set are reported.
- **Decoupling**: the guide names records and fields of Obelos alone, and no folder or template of one workspace.

---

## Considered Options

1. **Built-in sets**: the guide lives in the documentation of Obelos, and the package ships the criteria sets. The command `obelos check` reads the shipped sets beside the records given.
2. **Package path**: the guide and the sets live in Obelos, and the user adds the folder of the sets to each command.
3. **Copy in the workspace**: the guide stays in the workspace, and a template copies the sets into each workspace.

---

## Analysis of Options

### Individual Assessment

1. **Built-in sets**
* Pros:
  - No duplication: one copy of each set exists, in the package.
  - Usability: a mandate cites `criteria.obelos.claim-checks` like any other set.
* Cons:
  - Reliability: a user who also passes a copy of a shipped set reads two records with one identifier. An equal copy is read once, and a different copy is reported by the rule `unique`.

2. **Package path**
* Pros:
  - No change to the code.
* Cons:
  - Usability: each command names an internal folder of the installed package.

3. **Copy in the workspace**
* Cons:
  - No duplication: each workspace holds a copy that drifts from the package.
  - Decoupling: the guide serves one workspace, and other users of Obelos get no method.

### Summary: Comparison by Criteria

- **No duplication**
  - **Built-in sets**: HIGH (one copy in the package)
  - **Package path**: HIGH (one copy in the package)
  - **Copy in the workspace**: LOW (copies per workspace)
- **Usability**
  - **Built-in sets**: HIGH (citation by identifier)
  - **Package path**: LOW (internal path in each command)
  - **Copy in the workspace**: MEDIUM (template step)
- **Reliability**
  - **Built-in sets**: HIGH (version of the pin, conflict reported)
  - **Package path**: HIGH (version of the pin)
  - **Copy in the workspace**: LOW (silent drift)
- **Decoupling**
  - **Built-in sets**: HIGH (guide in the terms of the records)
  - **Package path**: HIGH (guide in the terms of the records)
  - **Copy in the workspace**: LOW (guide bound to one workspace)

---

## Conclusions

### Decision

**Chosen option**: Built-in sets

**Justification**: a single shipped copy, cited by identifier, removes the drift between workspaces without exposing an internal path.

### Final Answers

1. The method of a review belongs to the [peer-review guide](../guide/peer-review/index.md) of Obelos. Its [judgment rules](../guide/peer-review/judgment-rules.md) state each rule once.
2. The command `obelos check` reads the sets of `src/obelos/data/criteria/` beside the records given. A mandate cites a shipped criterion by the identifier of its set, such as `criteria.obelos.claim-checks`. A mandate kept in another repository also names the repository `obelos`, whose record registry lets Anagraphe resolve the citation at the commit that the repository pins.

---

## Implications

- **Shipped sets**: the [checks of a claim by the type of its supports](../../src/obelos/data/criteria/claim-checks.yml) and the [scales of strength of support and significance of findings](../../src/obelos/data/criteria/assessment-scales.yml).
- **Origin `obelos`**: a criterion stated by Obelos from refereeing practice, without a cited guideline, takes the origin `obelos`.
- **Identifiers**: a mandate selects each criterion identifier once, so a shipped check whose identifier a set of the user already uses is selected from one set only.
- **Record registry**: `config/anagraphe.yml` restricts the walk of Anagraphe to the package, and `.record-registry.yml` names the two shipped sets under the repository `obelos`.
- **Forms**: a form that lists the records of a workspace does not list the shipped sets until it reads the records of another repository.

---

## See Also

### Related Decisions

- [ADR 0003](0003-peer-review-records.md): Extends, with the method that fills the peer-review records.
- [ADR 0001](0001-citations-in-an-appraisal.md): Relates to, since a finding names a criterion by its identifier.
