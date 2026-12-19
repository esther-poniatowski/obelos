---
tags: [tasks]
---

# Obelos tasks

## Shared records

- [x] Review the [record model](docs/internals/record-model.md): the separation of the criteria set from the mandate, the concerns and questions, and the reasons of a finding. 🆔 record-model
- [x] Write the schemas of the source, the criteria set, the mandate and the appraisal. A finding names a claim or a step by its identifier, which no tool resolves until the schema of the reconstruction exists. Test each schema on a valid record and on one planted defect per rule. 🆔 evaluation-schemas ⛔ record-model
- [x] Publish the [review of an invented manuscript](examples/pooling-of-correlated-noise/README.md). 🆔 invented-review ⛔ evaluation-schemas
- [ ] Publish the assessment of a published study. 🆔 published-study-assessment ⛔ evaluation-schemas
- [ ] Implement a checker for the rules that a schema cannot state, such as a finding that cites a criterion absent from the mandate, or a result `met` that coexists with a finding `not-met` without stating a reason. 🆔 evaluation-checker ⛔ evaluation-schemas

## Peer review

- [ ] Write the schemas of the venue, the review, the round and the report, from the [existing forms of Geonexus](https://github.com/esther-poniatowski/geonexus/tree/8a8a0012cbd2d41570186ac672326915817734a8/config/peer-review). Replace each term specific to journals when another venue, such as a conference or a funding agency, needs the same field. 🆔 peer-review-schemas ⛔ evaluation-schemas
- [ ] Test an evaluation over two rounds: the findings of the first round keep their targets, and each one receives a status in the second round. 🆔 peer-review-rounds ⛔ peer-review-schemas

## Reconstruction

- [ ] Write the schema of the reconstruction after the first release of Logismos. Test that a finding reaches both the intended step and its passage. 🆔 reconstruction-schema ⛔ evaluation-schemas
- [ ] Report the claims affected by a failed step, with joint supports distinguished from independent ones. 🆔 affected-claims ⛔ reconstruction-schema

## Literature assessment

- [ ] Choose one actual review question as the test case of the module. 🆔 literature-pilot
- [ ] Write the schemas of a search and of a screening decision, and generate a comparison table across the studies retained for the question. 🆔 literature-schemas ⛔ literature-pilot, evaluation-schemas
