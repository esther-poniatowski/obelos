# Third Review of the Peer-Review Schemas

A third independent agent reviewed the decisions 0001 to 0004 and the [trial](trial.md) on 2026-12-19. The agent designed its own records first, ran two complete situations and a minimal review through the draft checker, and changed the trial records about 45 times, one change at a time. It read the earlier reviews last.

**Verdict of the reviewer:** [0001](../../adr/0001-citations-in-an-appraisal.md) accepted, [0002](../../adr/0002-statement-of-the-evaluated-work.md) and [0004](../../adr/0004-appraisal-across-versions.md) accepted with changes, [0003](../../adr/0003-peer-review-records.md) rejected because of the derived severity.

The column *Verified* states how the author of the proposal checked each objection: *run* on the trial records, *read* in the files, or *not run*. The researcher agreed on 2026-12-19 to the corrections of the severity, of the open points, of the versions, of the files and of the practices. The decisions include them, and the [trial](trial.md) covers them. The two entries below remained proposals until 2026-12-31. On that date, the researcher renamed `weakened` to `affected` in `obelos:appraisal@3`. The researcher also made optional, in `obelos:round@3`, the text of a comment that asks one question or requests one change.

## Severity

| Objection | Verified | Proposed correction |
| --- | --- | --- |
| The derived class is wrong in both directions. A wrong date that fails a required criterion is major, and an unusable protocol under a contributory criterion is minor. | read; the trial already holds the wrong sentence in the abstract | The evaluator states the role of each change, and the class follows from the role. |
| The class depends on an unrelated entry: without the result of the required criterion, the same defect becomes minor. | run | same |
| An open defect becomes minor when the authors rename or narrow the claim that it weakens. | run, in the earlier probe of the trial | same; in addition, a warning asks for a new finding |
| The trial prints the classes without comparing them with expected ones. A rule that makes every defect substantive still passes. | run | The trial asserts each expected class. |

The reviewer proposed the values `required` and `suggested` for each change. These values do not separate the classes, because a wrong date also requires a correction. The proposal therefore uses other values:

- `condition`: the favorable advice of the evaluator depends on the change, so the defect is *major*;
- `correction`: the authors must correct the text, but the advice does not depend on it, so the defect is *minor*.

A defect without remedy remains *decisive*, and an addition that no finding requires remains optional.

## Defects and questions that disappear

| Objection | Verified | Proposed correction |
| --- | --- | --- |
| A second round without `previous` loses every earlier defect, and the option *Accept* passes. | run | The rounds of one assignment must be linked, unless the venue excludes earlier reviews. |
| The status `partly-resolved` accepts a finding `met` as its only justification, and `resolved` accepts a finding `not-met`. | run | An open status cites at least one finding that is not `met`, and `resolved` cites none. |
| A question to the authors can be absent from every comment. | run | The question is shown, or omitted with a reason. |
| An open concern, an older question, or an undecided finding that the authors cannot settle is forgotten. | read | Each one needs an entry in the following appraisal, or a reason in the report. |
| A venue that ignores earlier reviews accepts no valid record when `previous` is present. | run | The field `previous` is excluded in this case. |
| A part file stops the checker. | run | Part files are joined before any rule applies. |

The reviewer would withdraw the part files. The researcher requested them for long sources, so the proposal keeps them.

## Ownership and names

| Objection | Verified | Proposed correction |
| --- | --- | --- |
| The inherited parts of a synopsis cite passages of the earlier source. | read | An inherited passage is read in the source of the synopsis that states it. The reviewer preferred a complete synopsis, which would repeat the unchanged parts. |
| The succession of versions is stated in two records, which can disagree. | read | The source states its previous version, and the synopsis no longer does. The appraisal keeps its own link, because a reply can concern an unchanged version. |
| A claim judged *central* by an evaluator does not belong to the statements of the authors, and it has no text. | read | The list holds the claims that the authors present as their main results, each with an optional statement. |
| The entry `dropped` accepts a name that never existed. | run | The checker reports it. |
| The round and the report always form a pair. | read | One record, named `round`. |
| `confidentiality: forbidden` states the opposite of the rule. | read | Each practice names an act, such as `share-the-work` or `keep-copies`. |
| A comment must repeat the text of the question or of the change that it cites. | read | The text becomes optional in this case. |
| `weakened` contradicts the usage of Geonexus, where a weakened support is not a lost one. | read | `claims_losing_support`, or a name that also covers contributions |
| The first appraisal advises against publication, and its report selects *Major revision*. | read | The first round now selects *Reject*, as its appraisal advises, and a command must display both before the submission. |

## Content that belongs to the editor

The reviewer found no judgment of ethics or misconduct in the records, the examples or the decisions. The field `identity_transparency` describes the procedure of the venue, and no rule reads it. The proposal removes it, and states any duty of the reviewer as a practice, such as `reveal-own-identity`.

## Size

A minimal review with two defects, one strength and one question takes eight files, of which six are new for each submission. One record for the round and the report saves one file per round, so seven files remain, of which five are new. A command must create the files, because writing them by hand would exceed the effort that a short review deserves.

## Limits

The classes expected by the reviewer are its own judgment. No actual review was used.
