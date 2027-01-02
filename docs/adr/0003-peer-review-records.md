# ADR 0003: Peer-Review Records

**Status**: Accepted by the researcher and implemented on 2026-12-19. The [second review](../audits/peer-review-schemas/second-review.md) rejected a separate record for the grading, and the [third review](../audits/peer-review-schemas/third-review.md) rejected a severity derived from the effect of a defect. The [trial](../audits/peer-review-schemas/trial.md) covers the present rules. On 2026-12-28, the researcher renamed the roles of a change `blocking` and `non-blocking`, and admitted the identity transparency of a venue and its actions on suspected misconduct. On 2026-12-29, after a comparison of the fields with the [vocabulary of peer review](../references/peer-review-vocabulary.md), the researcher renamed the list of decisive findings `critical_flaws` and the severity `decisive` `critical`, after the *critical flaws* of reviewer guides; the reader `organizers` became `editors`, the expertise levels became `expert`, `knowledgeable` and `passing-knowledge`, the minimum grade became `threshold`, and the assignment gained a `role`. [ADR 0006](0006-report-documents-and-overview.md) extends the round with the documents of the report, and keeps the severity. On 2026-12-31, `obelos:round@3` let a change repeat a change of an earlier round under `repeats`, in place of its text. The same major lets a comment that asks one question or requests one change omit its text. A criterion result whose status `met` or `not-met` contradicts its grade and the threshold of the mandate became a defect. On 2027-01-01, the commands `check` and `report-documents` were added to the implication "Limits", since the first displays the severity and the second writes it. The command `obelos scaffold` was added to the implication "Size", since it writes the files of a new review and of a new venue. On 2027-01-02, the scaffold of a review also wrote the synopsis and the nomenclature of the first round.

---

## Problem Statement

The peer-review module must replace the five [forms of Geonexus](https://github.com/esther-poniatowski/geonexus/tree/8a8a0012cbd2d41570186ac672326915817734a8/config/peer-review) and support their [method](https://github.com/esther-poniatowski/geonexus/tree/8a8a0012cbd2d41570186ac672326915817734a8/docs/practice/peer-review). It must also suit conferences and funding agencies, whose [practices](../references/review-practices.md) differ.

**Questions to be addressed**:

1. Which records does the module add?
2. Where are the effect of a defect, the requested changes and the recommendation held?
3. How is the severity obtained?

---

## Decision Drivers

In order of weight:

- **Decoupling**: the shared records hold no term of peer review, and hold every content that both uses of Obelos need.
- **No duplication**: each fact has one place.
- **Reliability**: each rule of the method applies, and a checker can report a missing or contradictory entry.
- **Flexibility**: the records suit a journal, a conference and a funding agency.
- **Usability**: the number of files per round stays low.

**Content admitted**: the records hold only what the reviewer judges, requests or must do. Ethics and suspected misconduct are judged by the editor or the organization, so no record and no example has a criterion for them. The venue records only the actions that it requires of a reviewer who suspects misconduct, because the reviewer must perform these actions. The venue also records its identity transparency, because this value decides whether the source of a round may name the authors. If the form of a venue asks the reviewer a question on such a subject, the question is an ordinary field of `report_form`.

---

## Considered Options

1. **Findings**: the effect, the severity and the changes are fields of each finding.
2. **Comments**: each comment of the report holds a severity and a change.
3. **Grading record**: one record of the module holds the effect, the changes, the status of earlier findings and the recommendation.
4. **Division by use**: the shared appraisal holds the effect and the status of earlier findings, and the round holds the named changes and the recommendation selected.

---

## Analysis of Options

| Driver | Findings | Comments | Grading record | Division by use |
| --- | --- | --- | --- | --- |
| Decoupling | low: changes requested by a venue in a shared record | medium | low: literature assessment cannot read the effect of a defect | high |
| No duplication | medium | low: the comment repeats the change | low: the effect appears in the finding and in the grading | high |
| Reliability | high | low: one severity for several findings | medium | high |
| Flexibility | medium | low: excludes forms without comments | medium | high |
| Usability | high | high | medium: one more file | high |

A grading record would be the better option if one set of changes served several reports.

---

## Conclusions

### Decision

**Chosen option**: division by use. [ADR 0004](0004-appraisal-across-versions.md) describes the shared part. The module adds three records.

**Venue**, one per journal, conference or funding agency:

| Field | Content |
| --- | --- |
| `name`, `organization`, `pages`, `submission_system`, `checked` | identification, and the date of the last check of the terms |
| `criteria` | the criteria set of the venue |
| `practices` | the acts of the reviewer, each with a permission `permitted`, `forbidden`, `conditional` or `unstated`, its conditions, the required actions and the sources; the acts `share-the-work`, `keep-copies`, `use-external-tools` and `involve-another-reviewer` each need an entry |
| `identity_transparency` | the identities that the review reveals, in the terms of the peer-review standard Z39.106-2023 of the National Information Standards Organization: `all-identities-visible`, `single-anonymized`, `double-anonymized`, `triple-anonymized` or `unstated` |
| `competing_interests` | the actions required of a reviewer with a competing interest, with the sources |
| `misconduct` | the actions required of a reviewer who suspects misconduct, with the sources |
| `earlier_reviews` | whether a reviewer must assess the response to earlier reviews, must ignore them, or receives no instruction |
| `requests_changes` | whether the venue asks the reviewer for changes |
| `report_form` | the named fields of the form, each with its label, its readers and any condition on them, whether it is mandatory, its options, and the criterion whose grade it receives |

**Assignment**, one per submission: `venue`, `contact`, `submission_number`, `expertise` by area and level, `competing_interests`.

**Round**, one per round of review:

| Field | Content |
| --- | --- |
| `assignment`, `appraisal` | the submission, and the evaluation of this round |
| `deadline`, `materials`, `requests` | the contents supplied by the venue |
| `changes` | named changes, each with its description, the findings that it removes and its `role`; an optional addition names a target and a benefit instead |
| `critical_flaws` | the findings that no change within the approach removes, each with the argument |
| `omitted` | the open findings, questions and concerns left out of the report, each with its address under `point` and the reason |
| `answers` | for each field of the form, the text, the option selected, or a list of comments |
| `completion` | the date and the receipt |

The appraisal names the source and the mandate, so neither the assignment nor the round repeats them. The round and its appraisal are created on acceptance, and the fields of the report are completed later. A reply without a new version opens a round with the same source.

A comment cites findings, questions or requests, and the changes of its round, and holds the wording sent. The order of the comments is the ranking chosen by the evaluator. A field that receives the grade of a criterion has no answer in the round. Two changes that cite one finding are both necessary. Alternatives belong to one change.

### Severity

The evaluator gives each change that removes a defect one of two roles:

- `blocking`: the favorable advice of the evaluator depends on the change;
- `non-blocking`: the evaluator asks for the change, but the advice does not depend on the change.

The evaluator still asks for a non-blocking change: the authors must correct a wrong date, although the advice does not depend on that change.

The severity of a finding follows from these entries, and no field repeats it:

| Severity | Condition |
| --- | --- |
| critical | listed under `critical_flaws` |
| major | cited by at least one change with the role `blocking` |
| minor | cited only by changes with the role `non-blocking` |

A venue that requests no changes, such as a funding agency, receives no severity. The entries `affected` of the appraisal do not determine the class. However, a command displays a note when a finding removes a support of a claim while every change that cites it is non-blocking.

### Checks before the submission

A command reports each of the following cases before the evaluator sends the report. A round in preparation may lack these entries.

- **Omission**: an open finding, question or concern is neither cited by a comment nor listed under `omitted`, or no comment answers a request of the venue. A finding `not-met` also needs a change or an entry under `critical_flaws`, unless it is omitted or the venue requests no changes.
- **Contradiction**: a finding has both a change and an argument against any change, or is both shown and omitted.
- **Visibility**: a finding or a question reaches the editors but not the authors.
- **Type**: a change, an argument against any change or a comment cites a question or a concern as a finding, or another unit as a question.
- **Succession**: the appraisals of two rounds of one assignment are not linked by `previous`. If the venue excludes earlier reviews, the link and the follow-up are excluded instead.
- **Form**: a mandatory field has no answer, or an option does not belong to the form.
- **Identities**: the source of a round names authors at a double- or triple-anonymized venue.

The command also displays the outcome of the appraisal beside the option selected and the severities, because no rule can compare a text with an option.

### Final Answers

1. The module adds the venue, the assignment and the round.
2. The appraisal holds the effect of each defect and the judgment of the evaluator, under `outcome`. The round holds the changes and the option selected for the recommendation.
3. The severity is read from the role that the evaluator gives to each change, so no command assigns a judgment.

---

## Implications

- **Trial**: the [trial](../audits/peer-review-schemas/trial.md) compares the severity of 17 findings with the class expected from the method of Geonexus.
- **Size**: a minimal review takes seven files. The venue and the criteria set serve several submissions, so five files are new for each one. These five files, with the synopsis and the nomenclature of the first round, are written by the command `obelos scaffold review`, and the two shared files by `obelos scaffold venue`.
- **Limits**: the severity is stated in no record written by the evaluator. The severity is displayed by the command `check`, and written by the command `report-documents` beside each open finding selected by a document. The effect of all changes together, which can justify a rejection, is stated only in the reason of the outcome.
- **Lost distinction**: no field separates a defect *demonstrated* from a defect *judged*.
