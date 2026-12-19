# Field Mapping of the Peer-Review Forms

Each table gives the place of the fields of one Geonexus form in the records of [ADR 0002](../../adr/0002-statement-of-the-evaluated-work.md), [ADR 0003](../../adr/0003-peer-review-records.md) and [ADR 0004](../../adr/0004-appraisal-across-versions.md). The forms were read on 2026-12-19, with the fields `argument` and `failed_target`, not yet committed in Geonexus.

## Journal

| Field | Place |
| --- | --- |
| `name`, `publisher`, `pages`, `submission_system` | venue, with `organization` for the publisher |
| `terms.identity_transparency` | no field: it describes the procedure of the venue |
| `terms.confidentiality`, `storage`, `tools`, `co_review` | venue, `practices` |
| `terms.competing_interests` | venue, `competing_interests`, with the sources |
| `terms.misconduct` | no field: suspected misconduct is judged by the editor |
| `criteria` | criteria set cited by the venue |
| `criteria.aspect` | no field: the identifier and the condition of the criterion state whether it concerns novelty or significance |
| `report_form` | venue, `report_form`, with `readers` as a list, and with `mandatory` and `options` |

## Review

| Field | Place |
| --- | --- |
| `journal`, `editor`, `manuscript.number` | assignment, `venue`, `contact`, `submission_number` |
| `manuscript.title`, `manuscript.authors.name` | source |
| `manuscript.authors.institution` | no field: the work gives the institutions, and each disclosed interest names its party |
| `scope` | mandate, `scope` |
| `expertise`, `competing_interests` | assignment, with the level of each area |

## Round

| Field | Place |
| --- | --- |
| `deadline`, `materials` | round |
| `materials.manuscript_file` | source, `version.location` |
| `materials.earlier_round` | appraisal, `previous` |
| `submission_state`, `confirmation` | round, `submission`, present once the report is submitted |

## Assessment

| Field | Place |
| --- | --- |
| `reconstruction.question`, `approach`, `contribution`, `prior_work` | synopsis |
| `reconstruction.argument`, `claims` | Logismos; the synopsis lists the main claims and gives their passages |
| `reconstruction.claims.out_of_scope` | appraisal, `coverage`, with the extent `not-examined` |
| `reconstruction.concerns` | appraisal, `concerns` |
| `claim_checks` | appraisal, `coverage`, with one entry per claim, and the findings on the claim |
| `earlier_findings` | appraisal, `follow_up` |
| `editor_requests` | round, `requests`; the answer is a comment of the round, which cites the request and the findings |
| `findings.id`, `location`, `judgment`, `failed_target` | appraisal, finding with its target and its reasons |
| `findings.kind` | criterion status for a defect or a confirmation; round, `changes`, for an extension |
| `findings.basis` | `undecided`, with a question to the authors, for *not verifiable*; the distinction between *demonstrated* and *judged* is lost |
| `findings.derivation_result` | a second finding, on the claim, under a criterion of truth |
| `findings.unsupported` | appraisal, `consequence.weakened` |
| `findings.confirms` | target of a finding `met` |
| `findings.consequence` | appraisal, `consequence.statement` |
| `findings.change`, `no_change_argument` | round, `changes` and `without_remedy` |
| `findings.severity` | read from the `role` of each change, or from `without_remedy` |
| `findings.prior_findings` | appraisal, `follow_up` |
| `overall_assessment`: support and significance terms | appraisal, grade of the corresponding criterion |
| `overall_assessment`: texts and strengths | round; the strengths cite findings `met` |
| `overall_assessment.recommendation` | round, option selected; the judgment and its reason are the `outcome` of the appraisal |
| rule `review-support-impact` | Logismos, which traces the claims affected by a failed unit; a checker can compare them with `weakened` |

## Report

| Field | Place |
| --- | --- |
| `responses.destination` | round, field of the report form |
| `responses.blocks` | round, comments |
| `blocks.comment` | the order of the comments addressed to the authors gives their number |
| `blocks.finding_ids` | round, findings and changes cited by the comment |
