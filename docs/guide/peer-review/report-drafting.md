# Report Drafting

The round holds one *answer* for each field of the report form of the venue that no grade fills: a text, the option of a menu, or the files of a field that receives files. A text answer holds one continuous text, several comments, or a text followed by comments, as defined in the [index](index.md). One comment can cite several changes and findings, and one finding can support several comments. A comment is substantive when it presents a substantive defect, as defined in the [judgment rules](judgment-rules.md).

## Answers

> [!IMPORTANT] Comment form
> Each comment must hold the five parts below, except that the consequence must be omitted from a comment that presents a non-blocking change or an optional addition ([numbered and located comments](https://explore.plos.org/reviewer-resources/how-to-write-a-peer-review), [specific and constructive criticism](https://www.grid.ucy.ac.cy/assets/files/resources/guide4newReferees.pdf)):
>
> | Part | Content | Rule |
> | --- | --- | --- |
> | title | the defect in words, from the title of the finding | The title must follow the number of the comment, and name the defect rather than its place. |
> | location | the section, equation, figure or line concerned | The location must follow the title in parentheses. A comment on the whole work names no location. |
> | issue | the statement of the passage, and the defect found in it | The issue must explain the defect named by the title, and must not restate the title. The form of the statement is fixed by the basis of the defect. A demonstrated defect must come with its derivation or counterexample. A defect that cannot be verified must be stated as a question to the authors. A judged defect must be stated with the prior work or the criterion compared. |
> | consequence | the main claim or the contribution left unsupported | The claim or the contribution must be named in a substantive comment that presents a blocking change or a critical flaw. |
> | change | the change that removes the defect, and the evidence that could settle it; for a critical flaw, the argument that no change within the approach removes it | A blocking change must be requested, whereas a non-blocking change must be suggested. The means of the change must be left to the authors. |
>
> The subject of each sentence must be the work or one of its parts, never the authors ([neutral phrasing](https://explore.plos.org/reviewer-resources/how-to-write-a-peer-review)). Each evaluative word, such as *trivial* or *incorrect*, must come with its criterion ([defensible terms](https://www.grid.ucy.ac.cy/assets/files/resources/guide4newReferees.pdf)).

The answers should be assigned to their fields first, then written in the order of the report to the authors ([peer-review report structure](https://explore.plos.org/reviewer-resources/how-to-write-a-peer-review)):

1. Create one answer for each field under `report_form` of the venue without a `criterion`. A field with a `criterion` receives the grade of the result of that criterion, and no answer. When no field is read by the editors alone, send the report to the editors as a message, and list the message under `correspondence`.
2. Write in the report to the editors the expertise recorded in the assignment and the checks recorded for each claim ([level of expertise and effort](https://www.grid.ucy.ac.cy/assets/files/resources/guide4newReferees.pdf)).
3. Add the parts recorded under `coverage` as `partly-examined` or `not-examined` ([parts not checked](https://www.cs.princeton.edu/~jrex/teaching/spring2005/fft/reviewing.html)).
4. Answer each request of the editors in the field named by the request, or else in the report to the editors, with a comment that cites the request under `requests`.
5. Open the report to the authors with a summary of the question, the claimed contribution and the main claims, in terms acceptable to the authors ([summary agreed by the authors](https://neurips.cc/Conferences/2024/ReviewerGuidelines)).
6. Follow the summary with the statements of the `overview` entries, and state each grade in words. Cite each key finding after the clause that it supports, with a citation of the [record model](../../internals/record-model.md). In a document of the round, the other key findings of the entry are printed after its statement, either between parentheses or in a sentence that opens with "See". Use the name of a grade only when the venue uses the same scale. The recommendation must stay out of this text unless the instructions of the venue ask to state it there, and a field for the recommendation is no such request ([recommendation kept confidential](https://www.grid.ucy.ac.cy/assets/files/resources/guide4newReferees.pdf)).
7. **Revision round:** follow the overview with the status of each earlier point, cited by the number of its comment in the earlier report. The reason of a withdrawn point must be stated here, whereas a point partly addressed or not addressed must refer to the comment of this report that presents it.
8. Write one substantive comment for each critical flaw and each blocking change, then one comment for each non-blocking change, in the order stated by the rule *Order of findings* of the [judgment rules](judgment-rules.md). Defects removed by one change should share one comment.
9. When the venue asks for the strengths of the work or for questions to the authors in sections of their own, write a section with the content `strengths`, which presents the findings `met`, or `questions`, which presents the open questions addressed to the authors.
10. Write the optional additions last, each marked as optional ([improvements separated from criticisms](https://www.grid.ucy.ac.cy/assets/files/resources/guide4newReferees.pdf)).
11. Number the comments of the report to the authors in their order. By default, each open finding of a section in a document of the round forms one comment. In a section with `numbering: groups`, each group of the grouping forms one comment, headed by its number and its title. The severity of that comment is the highest among the severities of its findings.
12. Cite under each comment the changes, the findings, the questions and the requests presented by the comment.
13. When the venue divides the report to the authors over several fields, place each part of the report in the field named after its content, keeping the order within each field.
14. When a field cannot hold the report, such as a field that displays no mathematics, write the report as a document of the round, whose sections select their content in order ([ADR 0006](../../adr/0006-report-documents-and-overview.md)). Upload each document in a field that receives files.
15. Record the exact label of the option to select in each menu.
16. Select in the field of the recommendation the option that names the decision of the table *Recommendation*. When the menu divides a decision, such as a rejection with or without resubmission, choose by the description of each option given by the venue.

In the invented example, the first comment presents the finding `neglected-covariances-at-large-size` and its blocking change in the five parts of the comment form:

> **1. Neglected covariances in large populations.** (Section 3, Equation (4)) The derivation of Equation (4) neglects the covariance terms of Equation (3). With the uniform covariance of Supplement A, the neglected sum exceeds the retained sum in every population of more than 101 neurons. The claim that the variance falls without limit therefore lacks support beyond this size. A restriction of the claim to populations much smaller than $1/\rho$, or a derivation of the lower bound of the variance, would remove the defect.

## Consistency checks

The agreement between the comments, the findings and the form is verified by the command `obelos check`. The following defects are reported:

- a mandatory field without an answer, an option absent from the form, or an answer to a field filled by a grade;
- at a venue that requests changes, a finding `not-met` cited by no change, and absent from `critical_flaws` and from `omitted`;
- at a venue that requests no changes, a round with changes or with critical flaws;
- a finding with both a change and an entry under `critical_flaws`, or a point both presented and omitted;
- a comment that cites a change or a request absent from its round;
- an open finding, an open question or an open concern presented by no comment and by no document, and absent from `omitted`;
- a change presented by no comment and by no document, or a request cited by no comment;
- a criticism or a question that reaches the editors but not the authors;
- a document uploaded by no answer, or a file that names a document absent from the round.

Once no defect remains, four cases to read again are listed: a minor finding that affects a claim, a major finding that affects none, a finding that affects only claims dropped by the version under review, and a passage affected alone that is cited by no part of the synopsis. Two checks must still be made by the reviewer:

1. Check that the option selected for the recommendation names the outcome of the round.
2. **Revision round:** check that each judgment that departs from the earlier report states the reason for the change ([consistency with the first review](https://www.cs.princeton.edu/~jrex/teaching/spring2005/fft/reviewing.html)).
