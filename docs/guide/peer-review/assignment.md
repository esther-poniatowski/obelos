# Review Assignment

No step of this phase requires reading the work. The decision on the invitation uses the invitation, the abstract and the terms of the venue. After acceptance, the reviewer must fill the venue record, the assignment, the source, the mandate and the first round. These records can be written with their identifiers and their links by the command `obelos scaffold`, as shown in the [usage guide](../usage.md#start-a-peer-review).

## Invitation

The decision on the invitation ends in a reply to the editors ([Committee on Publication Ethics guidelines for peer reviewers](https://members.publicationethics.org/sites/default/files/cope-ethical-guidelines-peer-reviewers-v2_0.pdf)):

1. Read the terms of the venue on the handling of works by reviewers, such as the sharing of the work, the use of tools and the competing interests.
2. Judge from the abstract or the summary whether the expertise of the reviewer covers the central methods and claims.
3. Check for competing interests with the authors or the work.
4. Check that the review can be completed by the deadline.
5. If the expertise of the reviewer covers only part of the claims, propose to the editors a scope limited to that part.
6. Disclose each competing interest to the editors.
7. Accept the invitation with the agreed scope and deadline, or decline it.

## Venue record

The venue record holds the data shared by every review for the venue. The record must be created at the first review for the venue. At each later review and at each revision round, the reviewer must compare it with the current pages of the venue, and record the date of the comparison under `checked`:

1. Record under `name`, `organization` and `submission_system` the name of the venue, its publisher or institution, and the system that receives reports. Add under `pages` a link to each page that states its policies or its guidelines.
2. Record the identity transparency of the venue under `identity_transparency`, as one value of the [peer-review terminology of the National Information Standards Organization](https://www.niso.org/publications/z39106-2023-peerreview): `all-identities-visible`, `single-anonymized`, `double-anonymized`, `triple-anonymized` or `unstated`.
3. Record under `practices`, for each act below, whether the venue permits it, forbids it, permits it under conditions or leaves it unstated. Add the conditions of a conditional act under `conditions`, each action required of the reviewer for the act, and the page or the message that states it:
   - `share-the-work`: sharing the work, its content or the report with a person or a service outside the venue;
   - `keep-copies`: keeping local copies of the materials;
   - `use-external-tools`: processing the work or the report with a tool outside the system of the venue;
   - `involve-another-reviewer`: reviewing with a mentee or a colleague.
4. Record under `competing_interests` the actions required of a reviewer with a competing interest, and under `misconduct` the actions required of a reviewer who suspects misconduct. Cite for each action the page or the message that states it.
5. Record under `earlier_reviews` whether the venue asks the reviewer to assess the earlier reviews of the work, and under `requests_changes` whether the venue asks the reviewer for changes to the work.
6. Write the criteria of the venue as a criteria set. Each criterion must state one condition on the work, and cite as its origin the page that states it ([soundness-only criteria](https://journals.plos.org/plosone/s/reviewer-guidelines), [originality and significance criteria](https://journals.aps.org/prb/referees/advice-referees-physical-review)). Link the set under `criteria`. A criterion that names novelty, originality or an advance over prior work must set `cites_prior_work: true`.
7. Record under `report_form` each field of the report form. Give each field its label and its readers, the options of a menu, the limits of the field under `constraints`, such as a field that displays no mathematics, and whether the field is mandatory or receives files. A field filled by a grade must name its criterion under `criterion` ([PLOS reviewer guidelines](https://journals.plos.org/plosone/s/reviewer-guidelines)).

> [!IMPORTANT] Shipped criteria sets
> Two criteria sets are shipped with Obelos, and can be cited by every mandate without a copy: the [checks of a claim by the type of its supports](../../../src/obelos/data/criteria/claim-checks.yml) and the [scales of strength of support and significance of findings](../../../src/obelos/data/criteria/assessment-scales.yml). Both sets are read by the command `obelos check` beside the records given. A mandate kept outside the repository of Obelos must name that repository in each citation, such as `{repository: obelos, id: criteria.obelos.claim-checks, unit: stated-assumptions}`, so that the citation is resolved by Anagraphe through the record registry of Obelos.

## Assignment

The assignment holds the facts shared by every round of one review. The reviewer must fill it once, after acceptance:

1. Link the venue record under `venue`, name under `contact` the person who requests the review, and record under `role` the role of the reviewer in the terms of the venue, such as a primary reviewer or an area chair.
2. Record under `submission_number` the number given by the venue to the first submission.
3. Record under `expertise` each area that bears on the central methods and claims of the work. Give each area the level of the reviewer, as judged at step 2 of *Invitation*:
   - `expert`: the reviewer publishes in this area;
   - `knowledgeable`: the reviewer uses the results or the methods of this area;
   - `passing-knowledge`: the reviewer follows an exposition of this area.
4. Record under `competing_interests` each competing interest disclosed to the editors, with the party concerned, the relation and the date of disclosure. An empty list states that the reviewer has none.

## Source and mandate

The source identifies the version under review, and the mandate states what the review decides:

1. Write a source with the title of the work and its version: a label, a date and the location of the files. At a double- or triple-anonymized venue, the source must name no author. At such a venue, a round whose source names authors is reported as a defect by the command `obelos check`.
2. Write a mandate. State under `decision` what the editors decide, and under `scope` the scope agreed at step 5 of *Invitation*.
3. Select under `criteria` each criterion of the venue, with the weight `required` when a failure is sufficient for a negative outcome, and `contributory` when the editors weigh the criterion with the others. The checks of each claim are added later, in the [claim assessment](claim-assessment.md).
4. When the venue grades the support of the claims or the significance of the work, select the matching criterion of the [scales of strength of support and significance of findings](../../../src/obelos/data/criteria/assessment-scales.yml), with the weight given by the venue.

## Round preparation

Each round starts from its materials, supplied by the venue. The round record holds the facts of one round, whereas the assignment serves every round and must stay unchanged. Each round is prepared in these steps:

1. Write the appraisal of the round, with its source, its mandate and its evaluator, and a round that links the assignment and this appraisal.
2. Record the deadline confirmed by the venue under `deadline`.
3. Record under `materials`, each with its type and its location, the supplements and the instructions supplied by the venue beside the work.
4. Restrict access to these materials to the reviewer and to the tools admitted under `practices`.
5. Store local copies in the folder of the review only when the act `keep-copies` is permitted under `practices`.
6. Record under `correspondence` each message exchanged with the venue outside the report form, such as the acceptance of the invitation.
7. Record under `requests` each request of the editors to the reviewer, such as a check of the supplement or, in a revision round, an assessment of the response to another reviewer. Each request must be answered in the [report drafting](report-drafting.md).
8. **Revision round:** record under `materials` the decision of the editors, such as a decision letter or a meta-review, and the response of the authors.
9. **Revision round:** when the venue supplies a new version, write a new source that names the earlier one under `previous`. After a reply of the authors alone, keep the source.
10. **Revision round:** write a new appraisal that names the earlier one under `previous`. Two rounds of one assignment are reported as a defect by the command `obelos check` when their appraisals are linked by no chain of `previous`. At a venue whose `earlier_reviews` is `ignore`, the new appraisal must omit both the link and the follow-up.
