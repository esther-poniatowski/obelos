---
tags: [tasks]
---

# Obelos tasks

## Shared records

- [x] Review the [record model](docs/internals/record-model.md): the separation of the criteria set from the mandate, the concerns and questions, and the reasons of a finding. 🆔 record-model
- [x] Write the schemas of the source, the criteria set, the mandate and the appraisal. A finding cites a claim, a support or a step by the address of its Logismos record, which no command resolves yet. Test each schema on a valid record and on one planted defect per rule. 🆔 evaluation-schemas ⛔ record-model
- [x] Publish the [review of an invented manuscript](examples/pooling-of-correlated-noise/README.md). 🆔 invented-review ⛔ evaluation-schemas
- [ ] Publish the assessment of a published study. 🆔 published-study-assessment ⛔ evaluation-schemas
- [x] Provide a command that validates the records of a folder. It applies the schemas and the [rules between records](src/obelos/shared_rules.py). It also displays the severity of each finding beside the outcome and the option selected. 🆔 evaluation-checker ⛔ evaluation-schemas
- [x] Provide a command that creates the files of a new evaluation, since a minimal review takes seven files. 🆔 evaluation-scaffold ⛔ evaluation-schemas
- [ ] Let `obelos scaffold` add the next round of a review: a source and an appraisal that each name their earlier record under `previous`, and a round, in the folder of the round. 🆔 scaffold-round ⛔ evaluation-scaffold
- [ ] Restore the earlier files when `obelos scaffold` fails during the final replacement. The function `write` of the [scaffold module](src/obelos/scaffold.py) replaces the files one by one, so a failure can leave some of them replaced, although the guide states that none is written. Remove also the temporary file whose own writing fails. 🆔 scaffold-partial-write ⛔ evaluation-scaffold
- [x] Remove the opening comment of the [venue scaffold](src/obelos/data/scaffolds/venue.yml), whose sentence "Several" was truncated, since the docstring of the scaffold module and the CLI reference state its facts. 🆔 scaffold-venue-comment ⛔ evaluation-scaffold
- [x] Settle the [open points of the trial](docs/audits/peer-review-schemas/trial.md#open-points) and the two remaining proposals of the [third review](docs/audits/peer-review-schemas/third-review.md): the name of the field `weakened`, and a comment without its own text. 🆔 open-record-points

## Peer review

- [x] Write the schemas of the venue, the assignment and the round, as the [decision on the peer-review records](docs/adr/0003-peer-review-records.md) describes them. 🆔 peer-review-schemas ⛔ evaluation-schemas
- [ ] Count a field of the report form whose reader is `public` as read by the authors in the [rules of a round](src/obelos/peer_review/rules.py). The function `_shown` looks for the reader `authors` alone, so the rule `hidden` reports each point shown in such a field, although the schema of the venue defines `public` as every reader. 🆔 public-reader ⛔ peer-review-schemas
- [x] Test an evaluation over several rounds: the findings of the first round keep their targets, and each one receives a status in the next round. 🆔 peer-review-rounds ⛔ peer-review-schemas
- [x] Test the forms that Ekphrasis generates from the new schemas. 🆔 peer-review-forms ⛔ peer-review-schemas

## Report documents

- [x] Write the schema of the resolved record of a report. The record holds the documents of a round and their sections, as the [decision on report documents](docs/adr/0006-report-documents-and-overview.md) defines them. It also holds the selection of the findings, their grouping and their severity, already computed. One resolved record covers one document of the round. 🆔 report-record ⛔ peer-review-schemas
- [x] Provide a command that writes the resolved record of a report from its records. The command writes the record and warns of each violation of a rule, but a violation of visibility stops it. 🆔 report-command ⛔ report-record
- [x] Ship default templates of the resolved record under the template contract `metaplasmos:record-template@1`, as data of the package, and test them with Metaplasmos. As answer 5 of the [decision of Metaplasmos on the reader of YAML records](https://github.com/esther-poniatowski/metaplasmos/blob/aeb52e9/docs/adr/0003-records-reader.md) states, only these templates and their tests depend on Metaplasmos, through an optional extra. 🆔 report-templates ⛔ report-record
- [ ] Provide an export command, in an optional extra, that writes the resolved records and converts them through the Python interface of Metaplasmos with a spec. Start only when a consumer has no build that chains the two commands, and after answer 5 of the decision of Metaplasmos is amended. 🆔 report-export ⛔ report-templates
- [x] Let a conversion spec set the form of the reference list that an overview entry prints, `(M1, M2)` or `See M1, M2.`, through the template parameter `reference_form`. 🆔 citation-form ⛔ report-templates
- [ ] Move the default templates to the contract `metaplasmos:record-template@3` once Metaplasmos publishes it. Declare each fixed string of the templates as a wording slot with its English default, keep the layout parameter `reference_form`, and raise the Metaplasmos pin. The request went to the owner of Metaplasmos on 2027-01-01. 🆔 template-wording ⛔ citation-form
- [ ] Document the wording slots of the default templates and their English defaults in the [CLI reference](docs/guide/cli-reference.md), as the [decision on the wording of the report templates](docs/adr/0008-wording-of-the-report-templates.md#implications) describes it, and test that the documented defaults match the declared ones. 🆔 template-wording-docs ⛔ template-wording
- [ ] Correct the message of `obelos report-documents` when the rule `contradiction` stops it for a finding with both a change and an argument against any change, or for an omitted finding with a change or an argument. The [message](src/obelos/cli.py) states "a document would show an omitted point or hide a point", and the help of the command names the same two cases alone. Decide first whether these contradictions must stop the command. Test each contradiction. 🆔 report-stop-message ⛔ report-command
- [ ] Report a round without any uploaded document in `obelos report-documents`. The command now creates an empty output folder and ends with status 0, without any message, as for `round.pooling.first` of the [invented review](tests/records/journal.yml). 🆔 report-without-document ⛔ report-command
- [ ] Handle an output folder or a file that cannot be written in `obelos report-documents`. The command now ends with a Python traceback and status 1, whereas `obelos scaffold` prints a message and ends with status 3. 🆔 report-write-error ⛔ report-command
- [x] Revise the implication "Writing the documents" of the [decision on report documents](docs/adr/0006-report-documents-and-overview.md). It states that Metaplasmos reads no structured record, but Metaplasmos now reads a YAML record through a template. 🆔 report-converter-note

## Approach and nomenclature

- [x] Write the schemas of the approach and of the nomenclature, as the [decision on both records](docs/adr/0005-approach-and-nomenclature.md) describes them, and test them on three [published studies](examples/published-studies/README.md). 🆔 approach-schemas ⛔ evaluation-schemas
- [ ] Link a method of the approach to its derivation in Logismos. 🆔 derivation-link ⛔ approach-schemas
- [x] Admit a component of an approach of major 3 as the target of an appraisal, through new majors of the appraisal, the round and the report document. Decide whether these majors name the record types of Obelos without a major, as in `obelos:approach`. The function `admits` already accepts such a name for every major. 🆔 approach-v3-targets ⛔ approach-schemas
- [x] Compare the records of the published studies with the articles. 🆔 published-study-check ⛔ approach-schemas
- [ ] Update the records of the published studies to the latest versions of the preprints: version 3 of Johnston and Fusi, and version 5 of Posani et al. 🆔 published-study-update ⛔ published-study-check

## Argument of the authors

- [x] Write the schema of the synopsis, which replaces the planned reconstruction, as the [decision on the evaluated work](docs/adr/0002-statement-of-the-evaluated-work.md) describes it. 🆔 synopsis-schema ⛔ evaluation-schemas
- [x] Report affected claims in Ekphrasis when the reviewer rejects a premise or inference. [Test joint supports, independent supports and the recorded consequences](https://github.com/esther-poniatowski/obelos/blob/62da891542458619483e0772bc33297e7ba9bca4/tests/test_obelos/test_record_rules.py#L217-L325). 🆔 affected-claims ⛔ evaluation-checker

## Literature assessment

- [ ] Choose one actual review question as the test case of the module. 🆔 literature-pilot
- [ ] Write the schemas of a search and of a screening decision, and generate a comparison table across the studies retained for the question. 🆔 literature-schemas ⛔ literature-pilot, evaluation-schemas
