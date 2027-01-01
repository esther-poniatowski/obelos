# ADR 0008: Wording of the Default Report Templates

**Status**: Accepted by the researcher on 2027-01-01. Since commit 0f31386, the default templates print the final period of a bold label inside the bold. The slots of answers 1, 2 and 4 take effect when the templates move to the contract `metaplasmos:record-template@3`.

---

## Problem Statement

The default templates of Obelos print fixed text absent from every field of the resolved record. This text includes the lead word "See" of a reference list, the label "Requested change:" and the period that ends a bold label. A consumer who wants this text in another language or another style must copy the whole template, and the copy also copies the algorithms of the template. The [review of the fixed text of record templates](../audits/template-wording.md) places the generic mechanism in Metaplasmos: each template declares its fixed text as wording slots, and Metaplasmos checks and prints their values. The [decision of Metaplasmos on the reader of YAML records](https://github.com/esther-poniatowski/metaplasmos/blob/9546003/docs/adr/0003-records-reader.md) owns the contract of the templates. Its amendment of 2027-01-01 adds the contract @3. The [answer 9](https://github.com/esther-poniatowski/metaplasmos/blob/9546003/docs/adr/0003-records-reader.md#final-answers) of the amended decision defines the wording slots, and its implications name the steps W1 to W6. The present record fixes the part that Obelos owns: the slots of its templates, their values and the layout around them.

**Questions to be addressed**:

1. Which fixed text does Obelos declare as slots, and which values does Obelos ship?
2. Does one slot open both the evidence of a reason and the reference list of an overview entry?
3. Does a record or the specification of each document set the words of a venue style?
4. Who sets the printed word of a passage type or of a part kind?
5. Where does the final period of a bold label sit?

---

## Decision Drivers

- **Separation of concerns**: a slot holds the words absent from every field, and the record holds the content. The template holds the layout, such as emphasis, the period of a bold label and the form of a reference list.
- **Flexibility**: a document in French or in the style of a venue takes a specification, and no copy of a template.
- **Decoupling**: the templates rely on the contract of Metaplasmos alone, and no record of Obelos carries a word of a template.
- **Consistency**: a label prints in one form in the Markdown output and in the LaTeX output.

---

## Considered Options

The review compares the designs of the mechanism in its [candidates](../audits/template-wording.md#candidates). Within the chosen design, each question admits the options below:

1. **Values shipped by Obelos**: English values only, or values in several languages.
2. **Lead words of citations**: one slot for the evidence and the reference list, or one slot each.
3. **Words of a venue style**: set by the venue record or the round record, or by the specification of each document.
4. **Words of an identifier**: a table slot of the specification, one slot for each identifier, a display label in the source record, or the identifier in words.
5. **Final period of a bold label**: inside the bold, after the whole label and its location, or outside the bold.

---

## Conclusions

### Decision

**Chosen options**, one for each question:

1. English values only;
2. one slot for each lead word;
3. the specification of each document;
4. a table slot of the specification;
5. the period inside the bold.

**Justification**: each choice leaves the words to the specification and the layout to the template. Therefore, one record prints in any language or venue style without a copy of a template, and the Markdown output and the LaTeX output print the same label.

**Discarded options**:

- **One slot for both lead words**: a house style may write "Cf." before the evidence and "See" before a reference list, and one slot forces one word on both.
- **Words set by a venue record or a round record**: Obelos would then need a wording mechanism of its own beside the slots of Metaplasmos, as candidate R8 of the review does. The specification of each document already covers a venue style.
- **One slot for each identifier**: a record declares its passage types and part kinds freely, so no template can declare a slot for each of them.
- **Display label in the source record**: the record fixes one word for each type, so one source cannot produce an English report and a French report.
- **Identifier in words**: the identifier also serves as an English word, so a French report prints "Theorem".
- **Period after the whole label, or outside the bold**: the Markdown output differs from the default LaTeX lead-in of Metaplasmos, `\textbf{Title.} (qualifier)`.

### Final Answers

1. Obelos declares as a slot each word printed by its templates and absent from every field, and ships the English values of these slots only. The routes by which the values of other languages reach a document belong to Metaplasmos. The parameter `reference_form` remains a layout parameter: it chooses between the parenthesized list and the sentence, and a slot sets the lead word of the sentence.
2. No: the evidence of a reason and the reference list of an overview entry each take a lead word of their own.
3. The specification of each document sets them. A venue record and a round record set no word of a template.
4. The specification sets it, through a table slot, as [answer 9](https://github.com/esther-poniatowski/metaplasmos/blob/9546003/docs/adr/0003-records-reader.md#final-answers) of the Metaplasmos decision defines it. An identifier absent from the table prints in words: the template replaces each hyphen with a space and capitalizes the first letter, as it does today. When a passage lacks both a source label and a title, the template also prints the identifier of the passage in words. An identifier keeps neither capitals nor the hyphens of compounds, so the title of the passage holds its exact words, as the table slot does for a type. The command `report-documents` warns of each passage that prints its identifier.
5. The period sits inside the bold for every bold label, and the location follows in parentheses, as in `**M1. Title.** (Section 3)`. The period belongs to the text of the template, as in `**{{ wording.x }}.**`, and never to the value of a slot. The [answer 9](https://github.com/esther-poniatowski/metaplasmos/blob/9546003/docs/adr/0003-records-reader.md#final-answers) of the Metaplasmos decision requires this placement for the terminator of strong emphasis that a template writes in its own text.

---

## Implications

- **Contract @3**: once Metaplasmos publishes the contract in its step W5, the two templates declare `metaplasmos:record-template@3` and their slots with English defaults. After this move, the test `test_each_template_declares_the_contract` expects @3, and the Metaplasmos pin rises in `pyproject.toml` and in `environment.yml`. The task `template-wording` of the [tasks](../../TODO.md) tracks this step.
- **Default output**: with the English values, the output of each template stays byte-identical to its output before the move.
- **Tests of the move**: a French specification changes every word slot, and the run rejects a misspelled slot. A value of the slot `evidence` leaves the lead word of the reference list unchanged, and a value of the slot `references_sentence` leaves the evidence unchanged. A French table of passage types prints "Théorème 2", and an unlisted identifier prints in words. Every bold label ends with its period inside the bold.
- **CLI reference**: the [CLI reference](../guide/cli-reference.md) lists each slot with its English default, and a test compares the list with the declarations. The task `template-wording-docs` tracks this step.
- **Record schemas**: the schemas stay unchanged, since no field of a record sets a word of a template.
- **Slot names**: the [verdict](../audits/template-wording.md#verdict) of the review proposes the names, and the task `template-wording` fixes them. The same task settles three choices that no decision fixes:
  - which punctuation marks, if any, a slot value carries, such as the colon of "Requested change:". The filter `lead_in` takes the terminator of its label as an argument, and a wording value may supply that argument, as the [Metaplasmos decision on lead-ins](https://github.com/esther-poniatowski/metaplasmos/blob/9546003/docs/adr/0005-lead-ins-of-paragraphs.md#final-answers) states;
  - whether passage types and part kinds share one table slot;
  - the default of each table slot.

---

## See Also

### Related Decisions

- [ADR 0006](0006-report-documents-and-overview.md): Extends, with the wording of the documents that a round describes.
- [Decision 0003 of Metaplasmos](https://github.com/esther-poniatowski/metaplasmos/blob/9546003/docs/adr/0003-records-reader.md): Relates to, since it owns the contract of the templates and the steps W1 to W6 of the contract @3.
