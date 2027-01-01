# Review of the Fixed Text of Record Templates

A record template of Metaplasmos prints fixed text absent from every field of the record, such as the lead word of a reference list or the label of a change. The parameter `reference_form` lets a consumer choose between two forms of reference list. Any other fixed text changes only through a copy of the whole template. On 2027-01-01, an independent agent, the reviewing agent, compared designs in which a consumer sets the fixed text without a copy of the template. The researcher required that a generalizable mechanism belong to [Metaplasmos](https://github.com/esther-poniatowski/metaplasmos), and that Obelos only instantiate it. The researcher also excluded the cost of migrating existing code from the criteria. The reviewing agent read both repositories without changing them. The reviewing agent built its own candidates first. Only then did it compare them with the three options of the implementing agent, the agent that had added the parameter `reference_form`:

- A1, the fixed words of the current templates;
- A2, one string parameter per phrase;
- A3, one pattern per construct.

**Verdict:** each template declares its fixed text as wording slots, under a new contract `metaplasmos:record-template@3`. Metaplasmos supplies the contract and the reader that checks and prints each value. In a later step, the writers of Metaplasmos receive template keys for their own fixed text, such as the period of a lead-in. Obelos declares only its slot names and their English defaults. The researcher approved the verdict and the [decisions](#decisions) on 2027-01-01.

The reviewing agent verified the factual claims of this record in the code or with read-only commands, run under Jinja 3.1.6 and Python 3.12. A claim marked *from memory* remains unverified. Among the reference frameworks, each claim carries its status: verified, from memory, or a design assumption.

## Fixed text of the templates

The line numbers refer to `src/obelos/data/report-document/templates/parts.md.j2` at commit 5765f79. Commit 3aee6da inserts two lines of comment before line 7 and replaces line 8 with two lines. Therefore, in the current file, line 7 lies two lines lower, and every line from 9 on lies three lines lower. The document template `report-document.md.j2` prints no fixed text: its headings pass through the filter `heading`, and its titles and texts come from the record.

| ID | Line | Fixed text or rule | Function | Class |
| --- | --- | --- | --- | --- |
| F1 | 22 | `in` | connects a passage to its container, as in "Theorem 2 in Section 3" | word |
| F2 | 35 | `Whole work` | labels a target on the whole work, printed at lines 184 and 218 | word |
| F3 | 96 | `See` | opens the citation of a work among the reasons | word |
| F4 | 104 | `Requested` | labels a blocking change | word |
| F5 | 104 | `Suggested` | labels a non-blocking change | word |
| F6 | 104 | `change:` | closes the label of a change | word and punctuation |
| F7 | 129 | `*No change removes the defect:*` | labels the reason of a critical finding | word, markup and punctuation |
| F8 | 172 | `See` | opens the reference list of an overview entry in the form `sentence` | word |
| F9 | 201 | `*Optional.*` | marks an addition without a role | word, markup and punctuation |
| F10 | 8, called at 16, 20 and 220 | `replace("-", " ") \| capitalize` | turns an identifier into words, such as a passage type or a part kind | algorithm that produces words |
| F11 | 104 | `role == "blocking"` | selects Requested or Suggested | selection |
| F12 | 201 | `"role" not in c` | selects Optional | selection |
| F13 | 16 | a space between type and label | orders the type before the label, as in "Equation 4" | word order |
| F14 | 40 | `,` and a space | separates the claims of a location | punctuation |
| F15 | 51 | `.` and a space | separates a reference and a title, as in "M1. Title" | punctuation |
| F16 | 52 | a space and `(`, then `)` | enclose the location inside a label | punctuation |
| F17 | 96 | `,` and a space | separates a cited work and its optional location | punctuation |
| F18 | 96 | `.` | ends the evidence sentence | punctuation |
| F19 | 109 | `.**` | ends a change title, inside the bold | punctuation |
| F20 | 120 | `.` | ends the label of an open finding, outside the bold | punctuation |
| F21 | 137 | `.` | ends the label of a strength, outside the bold | punctuation |
| F22 | 166 | `–`, the en dash | joins the ends of a range, as in "m1–m3" | punctuation |
| F23 | 172 | `,` and a space | separates the references in the form `sentence` | punctuation |
| F24 | 172 | `.` | ends the reference list in the form `sentence` | punctuation |
| F25 | 174 | `(` and `)` | enclose the reference list in the form `parenthesized` | punctuation |
| F26 | 174 | `,` and a space | separates the references in the form `parenthesized` | punctuation |
| F27 | 184 | `.**` and a space | ends the bold lead-in of an entry, inside the bold | punctuation |
| F28 | 189 and 190 | `statement[:-1]` followed by `.` | moves the final period after the parenthesized references | placement algorithm |
| F29 | 188, 190 and 192 | a space | separates a statement and its references | punctuation |
| F30 | 197 | `.` and a space | ends the label of a question, outside the bold | punctuation |
| F31 | 212 | `.` and a space | separates the reference and the basis of a group title | punctuation |
| F32 | 18, 27, 51, 109 and 184 | `trim(".")` and `replace("\n", " ")` | strip the final period and the line breaks supplied by the record | normalization |
| F33 | 51, 109 and 184 | `**` | sets labels in bold | markup |
| F34 | 104, 129 and 201 | `*` | sets labels in italics | markup |
| F35 | 197, 201 and 205 | the marker `-`, the same marker indented by two spaces, and `indent(2)` | lay out list items | markup |
| F36 | 82 and 132 | a space or a blank line | continues a paragraph or starts a new one, and so decides whether the lead-in reader finds a bold label at the start of a paragraph (C3) | markup |
| F37 | 157 and 165 | a run of more than two consecutive ranks of one severity | decides when references print as a range | house-style rule |

The evidence sentence of F17 and F18 needs either two slots or an optional placeholder, since the record may omit the location of a cited work. The final period sits inside the bold in F19 and F27, and outside it in F20, F21 and F30. [Decision](#decisions) D15 settles this difference: every bold label ends with its period inside the bold.

The filter `capitalize` of F10 lowered every letter after the first. Commit 3aee6da has since replaced it, so that an identifier such as `SVD-step` keeps its capitals and prints as "SVD step".

Other text visible to a reader already has an owner outside the template:

- the references such as "M1" come from the resolved record: Obelos computes them from the patterns of `data/report-document/reference-patterns.yml`, and a round overrides the patterns under `reference_patterns`;
- the section titles come from the round record, in the language of its author.

The properties of the fixed text vary across three contexts designed by the researcher:

- other producers of records;
- documents in other languages;
- other house styles.

In the current templates, no unit owns the following properties:

- the wording and the language of each word;
- the display words of the identifiers of a schema, such as the passage types and the part kinds of F10;
- the capital or small first letter, set by the position of the word in the sentence;
- the punctuation, apart from the two forms of the parameter `reference_form`;
- the word order between a type and its label;
- the version of a change of wording, since no identifier versions the interface of a template.

## Couplings

Each row states one coupling among Metaplasmos, the Obelos templates and a consumer specification. The column *Form* classifies each coupling in the taxonomy of connascence.

| # | Participants | Form | Strength | Removed by |
| --- | --- | --- | --- | --- |
| C1 | Obelos templates and consumer | value: the words are unreachable, and a copy of the template also copies its algorithms, and the copies drift from their source | high | named slots with defaults, set without a copy |
| C2 | the value of `reference_form`, its wording and its punctuation | meaning: the value `sentence` stands for "See", `,` and `.` together | medium | placement separated from the strings |
| C3 | the lead-in `**X.**` of the template, the lead-in reader, the LaTeX `lead_in_template` and the Markdown writer | meaning and value: two or three units own the period of a lead-in | medium | the template emits the lead-in, and each writer owns its punctuation through a template key |
| C4 | the range dash of the template, the reference patterns of Obelos and the rank fields | value: one convention kept in two places with two override routes | medium | one owner for the display of references |
| C5 | Obelos templates and the Jinja built-ins `upper`, `trim`, `unique` and `indent` | name and algorithm through an interface undeclared by any contract | medium | a contract that lists its guaranteed filters |
| C6 | the identifiers that a record declares, such as passage types and part kinds, and the printed words of F10 | meaning: an identifier doubles as an English word | medium to high | a table of display terms keyed by value |
| C7 | the enumeration `role` and the words of F11 and F12 | meaning: the schema forces the selection of a word, but not its wording | low | a selection keyed by role |
| C8 | a parameter value, the Markdown reader and the template | type: a value reads as Markdown, and no declaration states its kind | medium | a declared kind, literal by default |
| C9 | `report-document.md.j2` and the macros of `parts.md.j2` | position: each value passes through macro arguments, because the render context reaches the main template only, and a macro imported without context cannot read the variable `parameters` | medium, growing with each string | a value exposed as a global of the environment |
| C10 | the parameters or default words of a template and the consumer specifications | name and value without a version | low, across repositories | a versioned identifier of the interface |
| C11 | the Obelos guide and the template | meaning; forced, since the guide defines the comment form | low | none required |
| C12 | the writer keys `*_template` and the record-template parameters | convention: two syntaxes and two validations for a string with placeholders | low to medium | one placeholder convention for both |
| C13 | the document language and the section titles, reference patterns, template words, quotation template and LaTeX preamble | value: one constraint across five places, with no owner | high: a French document prints "Requested change:" in English | one language value, read by every unit that prints fixed text |
| C14 | the hard-coded `**….**`, `(…)` and `"…"` of the Markdown writer, and the house style of a consumer | value | low to medium | template keys for the Markdown writer |

## Reference frameworks

| Framework | Mechanism | Implication | Verification |
| --- | --- | --- | --- |
| Jinja i18n with gettext | `_()`, `{% trans %}` and `{% pluralize %}`; catalogs per language | the extension works in the sandbox and reaches imported macros; the message identifiers of candidate X2 are the English source text | verified: the sandbox and the imported macros; a design assumption of X2: the identifiers |
| CSL (Citation Style Language) locales | terms per language, with affixes and delimiters in the style | separates words per language from the structure of the style; no CSL locale of TeX Live 2026 defines a term `see` or a `citation-range-delimiter` | verified: the locale terms; from memory: the affixes and delimiters |
| biblatex | `\DefineBibliographyStrings`, with `see`, `seealso` and `in`, and `\bibrangedash` per language | the range dash is language data; `french.lbx` maps `see` to "cf.", so a language can replace the word "see", and a house style may want "Cf." for evidence only (D7) | verified: the strings and the French value |
| Pandoc | translation files per language selected by `lang` | a converter can own an overridable table of terms; Pandoc 3.9 defines `See` and `SeeAlso` | verified: the translation files and the two terms; from memory: the selection by `lang` |
| MessageFormat of ICU (International Components for Unicode) and CLDR (Common Locale Data Repository) | `select` and `plural` messages; list and range patterns per locale | list and range punctuation can follow locale data | from memory |
| Python `str.format` | named placeholders | the Metaplasmos writer keys already use this syntax | verified |
| Sphinx themes and Hugo | the tool installs the mechanism, the theme ships defaults, the project overrides them key by key | layers tool, producer and consumer | from memory |

## Criteria

The criteria derive from three sources. First, the instructions of the researcher mandate seven design principles:

- separation of concerns;
- modularity;
- flexibility;
- configurability;
- robustness;
- testability;
- user-friendliness.

The couplings above form the second source. As the third source, the researcher stated the qualities of this review in this order:

1. modularity;
2. flexibility;
3. configurability;
4. extensibility;
5. clarity;
6. user-friendliness;
7. robustness.

The criterion K1 counts the couplings that remain, and it weighs most.

| # | Weight | Criterion | Test |
| --- | --- | --- | --- |
| K1 | 15 | removal of couplings | the couplings C1 to C14 that remain, and the participants of each |
| K2 | 14 | one owner for each varying property | the properties without an owner, or with two, that remain |
| K3 | 13 | the generic mechanism in Metaplasmos | a second producer, such as a glossary of teaching notes, sets "Voir aussi" and a separator `;` with no change to Metaplasmos and no code copied from Obelos |
| K4 | 12 | separation of word, dash, language and placement | each of the four changes takes one setting and no copy of the template |
| K5a | 11 | flexibility | a new language or house style takes one artifact, and the number of values does not grow with the product of language, style and form |
| K5b | 10 | extensibility | a new slot or a new producer leaves every existing specification valid and its output unchanged |
| K6 | 9 | configurability | every fixed text of the inventory can be set without a copy, and the setting inherits from the specification to the document to the part |
| K7 | 8 | robustness | a misspelled key stops the run before any write, a value with `*` prints literally, and a missing translation has a declared behavior |
| K8 | 7 | versioning | each published change names the identifier whose version rises |
| K9 | 6 | testability | Obelos tests its defaults and one override without a copy, and Metaplasmos tests the mechanism on a record of another domain |
| K10 | 5 | clarity | the mechanisms and syntaxes learned by a consumer to change all fixed text of one document |
| K11 | 4 | user-friendliness | the lines of specification that switch a document to French or choose the sentence form |
| K12 | 3 | domain neutrality of Metaplasmos, also a gate at a score of 2 | each name reads naturally for a glossary and for a business report |
| K13 | 2 | producer independence and output coverage | no Obelos code outside the templates imports Metaplasmos, and one setting changes the LaTeX and the Markdown output alike |
| K14 | 1 | single derivation | no derived value, such as a rank or a reference, is computed twice |

Every principle and every stated quality maps to a criterion. The candidate table reports dependency cost without a score, since dependency cost lies outside the principles and the stated qualities.

## Candidates

The prefix of each candidate names its origin:

- A, an option of the implementing agent;
- R, a candidate of the reviewing agent, built before the reviewing agent read the A options;
- X, a combination of A and R candidates, built by the reviewing agent to reconcile both sets.

The combinations absorb five R candidates, so their numbers have no row of their own:

- X1 joins the declared slots of R3, the typography filters of R6 and the language key at the root of the specification of R12;
- X2 joins the gettext catalogs of R4, the filters of R6 and a language key;
- X3 adds to X1 the generic words per language of R5;
- R2, one string parameter per slot, is the same candidate as A2.

R7 gives each writer of Metaplasmos template keys for its fixed text. For the Markdown writer, a lead-in template and a quotation template replace the punctuation hard-coded today. R7 scores only as part of X1+R7.

| Candidate | Design | Host of the mechanism | Total of 360 | Dependency cost, not scored |
| --- | --- | --- | --- | --- |
| **X1+R7** | X1, extended to the fixed text of the writers by R7 | Metaplasmos | **343** | none; locale data to maintain if Metaplasmos ships typography defaults per language |
| **X1** | declared wording slots with checked placeholders and literal values, a language key, and the filters `join_list` and `collapse_ranges` | Metaplasmos | **322** | none; locale data to maintain if Metaplasmos ships typography defaults per language |
| X3 | X1, extended with generic words per language shipped by Metaplasmos | Metaplasmos | 319 | word data to maintain, or Babel for CLDR data |
| R9 | files of words per language shipped by the producer and loaded by Metaplasmos | Metaplasmos loads, Obelos supplies | 250 | none |
| R3 | only declared and checked wording slots | Metaplasmos | 243 | none |
| X2 | gettext through the Jinja i18n extension, with a language key | Metaplasmos | 242 | catalog compilation with msgfmt or Babel |
| R8 | words resolved by Obelos into the resolved record, overridable by the round | Obelos | 198 | none |
| A2 | one string parameter per phrase under contract @2 | Obelos | 165 | none |
| R10 | a library of macros in Metaplasmos imported by producers | Metaplasmos | 159 | none |
| A3@2 | one pattern per construct, such as `"See {references}."`, under contract @2 | Obelos | 136 | none |
| R1 | one template per language or style | Obelos | 101 | none |
| R11 | a default template that prints structure only, or the template of the consumer in place of any default | consumer | 87 | none |
| A1 | fixed words, with a copy of the template to change them | Obelos | 70 | none |
| R13 | fixed text moved into the statements of the records | the author of the record | 52 | none |

The scores of each criterion, from 0 to 3, are:

| Criterion | A1 | R1 | A2 | A3@2 | R3 | X1 | X1+R7 | X2 | X3 | R8 | R9 | R10 | R11 | R13 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| K1 | 0 | 1 | 1 | 1 | 2 | 3 | 3 | 2 | 3 | 1 | 2 | 1 | 0 | 0 |
| K2 | 0 | 1 | 1 | 1 | 2 | 2 | 3 | 2 | 2 | 2 | 2 | 1 | 1 | 0 |
| K3 | 0 | 0 | 1 | 1 | 2 | 3 | 3 | 3 | 3 | 0 | 2 | 2 | 0 | 0 |
| K4 | 0 | 0 | 1 | 1 | 2 | 3 | 3 | 2 | 3 | 2 | 2 | 1 | 0 | 0 |
| K5a | 0 | 0 | 1 | 1 | 1 | 3 | 3 | 3 | 3 | 2 | 2 | 1 | 0 | 0 |
| K5b | 2 | 1 | 2 | 2 | 2 | 2 | 2 | 1 | 2 | 2 | 2 | 2 | 2 | 1 |
| K6 | 0 | 0 | 1 | 1 | 2 | 3 | 3 | 2 | 3 | 1 | 2 | 1 | 0 | 0 |
| K7 | 2 | 2 | 2 | 0 | 3 | 3 | 3 | 1 | 3 | 2 | 2 | 1 | 1 | 1 |
| K8 | 1 | 1 | 1 | 0 | 2 | 2 | 2 | 1 | 2 | 3 | 2 | 2 | 3 | 2 |
| K9 | 1 | 2 | 3 | 2 | 3 | 3 | 3 | 2 | 3 | 3 | 3 | 2 | 1 | 1 |
| K10 | 1 | 1 | 2 | 2 | 2 | 2 | 3 | 1 | 2 | 1 | 2 | 1 | 1 | 0 |
| K11 | 0 | 2 | 1 | 1 | 1 | 3 | 3 | 3 | 3 | 1 | 2 | 0 | 0 | 0 |
| K12 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 2 | 3 | 3 | 2 | 3 | 3 |
| K13 | 2 | 2 | 2 | 2 | 2 | 2 | 3 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| K14 | 3 | 1 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 0 | 1 |

Each candidate below X1+R7 loses for a reason named by a criterion:

- **X1** leaves the period of a lead-in and the quotes of the Markdown writer inside the writers, so the punctuation of a lead-in keeps two owners (C3 and C14; K2, K10 and K13).
- **A3@2** prints `See.` and silently drops the references when a pattern lacks `{references}`, because `str.format` ignores unused arguments. An unknown placeholder raises a `KeyError` left uncaught by `records.py`, so the user receives a traceback (K7). The names of its placeholders carry no version (K8). Under X1, Metaplasmos lists the fields of each value with `string.Formatter().parse` and rejects a missing or undeclared field before any write. This check removes the objection that no unit can verify a pattern. The objection of a second templating language survives in part. The author of a template reads two substitution syntaxes, the Jinja syntax and the placeholders `{name}`. The consumer reads only one, the syntax of the existing writer keys `write.latex.*_template`.
- **A2** reads each value as Markdown, so a `*` in a value becomes emphasis (C8). A French document needs six settings. The punctuation stays in the template. Each string passes through macro arguments (C9).
- **X2** keys each message by its English text. Each change of a default wording orphans every translation of it. Without an extraction step, a misspelled identifier passes unnoticed. A missing translation falls back to English in silence (K5b, K7, K8). If a string depended on a count, two candidates would win: X2, whose gettext catalogs handle plurals, and X1 with plural forms added to its slots.
- **X3** makes Metaplasmos choose which words count as generic, and so curate a vocabulary across domains (K12).
- **R9** leaves the language and the typography without an owner (C13).
- **R3** leaves the language and the typography without an owner, as R9 does.
- **R8** gives each producer its own mechanism (K3), although it versions every change through the round schema (K8).
- **The five remaining candidates** (R10, R1, R11, A1 and R13) leave the words or the punctuation without a consumer route (K1 to K6).

## Verdict

The verdict is X1+R7, the highest total. The reviewing agent made R7 conditional on the answer of the researcher. [Decision](#decisions) D1 brings the fixed text of the writers into scope and places it in a step after the reader of contract @3. Three units divide the ownership:

- **Metaplasmos** owns:
  - the declaration comment `{# wording: ... #}` of contract @3, in which an identifier versions the slots and each slot declares a `default` and its `placeholders`;
  - checking each value before any write, and printing each value as literal text;
  - the object `wording`, exposed as a global of the environment, so that macros imported without context see it;
  - passing the values down from the specification to the document to the part;
  - one language key at the root of the specification, shared with the writers, that selects a set of values;
  - loading the values of other languages from the specification or from files packaged by a producer;
  - the filters `join_list` and `collapse_ranges`, and their slots `list_separator` and `range_separator`;
  - the lead-in template and the quotation template of the Markdown writer, by R7.
- **Obelos** owns:
  - its slot names and their English defaults;
  - the layout of the comment form;
  - the layout parameter `reference_form`.
- **The consumer** owns the language and the overrides of each slot.

Decision D14 removes C6. The verdict leaves four couplings in place:

- C3 remains until step S6 gives the lead-in of the Markdown writer a template;
- C5 remains, since no step lists the Jinja built-ins guaranteed by a contract;
- C7 remains, since the field `role` of a change still selects its label;
- C11 remains, since it is forced.

The reviewing agent proposed the following slot names for the Obelos templates. No decision fixes them, and step S7 settles them:

- `evidence` and `references_sentence`, two slots by D7;
- `references_parenthesized`;
- `requested_change`, `suggested_change` and `optional_change`;
- `no_change`;
- `within` and `whole_work`.

Each unit admits its members by one rule:

| Unit | Membership rule | Excluded neighbors |
| --- | --- | --- |
| reader of records in Metaplasmos | converts any YAML record through a template without knowing its schema | the slot names and the domain words of a producer |
| `wording` | strings printed by the template as literal text, supplied by no field, set per document and language | `reference_form`, a choice of structure; the section titles, fields of the record; the references, derived values |
| `parameters` | choices that change the structure of the output, not its words | the word "See" |
| filters of typography | operations on lists and ranges whose punctuation is a wording slot of Metaplasmos | the casing of words, still without an owner |
| Obelos templates | lays out a record `obelos:report-document` in the comment form of the Obelos guide, with the slot names and defaults of Obelos | the algorithm of ranges and the choice of language |

The following names read naturally for a glossary of teaching notes and for a business report:

- the object and its declaration key, `wording` and `placeholders`;
- the filters and their slots, `join_list`, `list_separator`, `collapse_ranges` and `range_separator`;
- the arguments of `collapse_ranges`, `minimum`, `group` and `ordinal`;
- the language values, written as the tags of BCP 47 (Best Current Practice 47), the standard of the Internet Engineering Task Force for language tags.

Three names fail by collision:

- `terms`, with the field `term` of a glossary record;
- `labels`, with the group `read.labels` of Metaplasmos;
- `range`, with the Jinja global of that name.

## Decisions

The implementing agent derived a recommended answer to each question from the review. The researcher approved the answers D1 to D13 on 2027-01-01 ("I approve."). The same day, the researcher chose the recommended answers D14 and D15 among the options of two questions. The [decision record 0008](../adr/0008-wording-of-the-report-templates.md) of Obelos records, for the Obelos templates, the decisions D7, D10 and D15 and the parts of D3 and D14 that concern Obelos.

| # | Decision | Answer |
| --- | --- | --- |
| D1 | Does the design cover the fixed text of the writers, such as the period of a lead-in and the quotes of the Markdown writer? | yes, in a step after the reader of @3 |
| D2 | Does Metaplasmos ship generic words per language, such as "see" and "in"? | no |
| D3 | Who supplies the values of other languages? | the specification, or files packaged by a producer and named by `{package, path}`; Obelos ships English only |
| D4 | Where does the language key live? | at the root of the specification, shared with the writers |
| D5 | Does a slot hold literal text or Markdown? | literal text only; emphasis stays in the template |
| D6 | What prints when a slot has no value for the selected language? | its default, with a warning that names the slot |
| D7 | Does one slot serve the evidence and the reference list? | no: the evidence and the reference list take two slots |
| D8 | Which identifier versions the slots of a template? | an identifier in the declaration of the template |
| D9 | Is the collapse of ranges generic? | yes: a filter of Metaplasmos |
| D10 | Can a venue or a round record set the domain words? | no: the specification of each document covers a venue style |
| D11 | Do the slots need plural or agreement forms? | no |
| D12 | Does Metaplasmos check the contract of imported templates? | yes |
| D13 | Does dependency cost weigh in the choice? | no; the record reports it |
| D14 | Who owns the printed word of an identifier declared by a record, such as a passage type or a part kind? | the specification, through a wording slot whose value is a table keyed by identifier, set per document and language; an identifier absent from the table prints in words |
| D15 | Where does the final period of a bold label sit? | inside the bold, for every label; a location follows in parentheses, as in the default LaTeX lead-in of Metaplasmos |

## Migration steps

| Step | Depends on | Affects | Publishes | Gate, with a known-bad input rejected by the gate |
| --- | --- | --- | --- | --- |
| S1 Metaplasmos amends its architecture decision record 0003 with contract @3 and the decisions | the decisions | the decision records of Metaplasmos | a decision | each name passes the neutrality test; the gate rejects a draft that names a producer or ships a domain word |
| S2 Metaplasmos catches `LookupError` in the rendering of a record | none | the reader of records | a fix under @1 and @2 | when a template formats an unknown field, the run stops with a `RecordError` that names the template, not with a traceback |
| S3 Metaplasmos reads contract @3, and keeps @1 and @2 | S1 | the reader of records and its tests, with a new fixture from a second domain, a glossary, under @3, beside the fixtures under @1 | `metaplasmos:record-template@3`, with an identifier of the slot interface in the declaration; the wording values; the language key at the root of the specification, shared with the writers; the values of other languages, read from the specification or from a producer file named by `{package, path}`; slots whose value is a table keyed by identifier, by D14 | Before any write, the run stops on `See {refs}.` for a slot that declares `references`, on a value without a required placeholder, and on `{references.__class__}`, `{0}` and `{references!r}`. The run also stops on a misspelled slot, on a declaration without an identifier, and on a `{package, path}` that names no file. A value `*x*` prints its asterisks. When a template @2 reads `wording`, the run fails on its version. A producer file supplies the French values of the glossary fixture. Under the language `fr`, a slot without a French value prints its default with a warning that names the slot, and a run that prints the default without that warning fails the gate. A table slot returns the entry of a listed identifier and no value for an unlisted one, and a table entry that is not a string stops the run. |
| S4 Metaplasmos adds `join_list`, `collapse_ranges` and their two slots | S3 | the filters of the reader | filters under @3 | a non-integer ordinal raises `RecordError`; a run of two stays uncollapsed under `minimum=3`; `range_separator: "-"` prints `1-4` |
| S5 Metaplasmos documents the wording and publishes a revision | S3, S4 | the guide of Metaplasmos | a revision | the examples of the guide run as tests |
| S6 Metaplasmos adds templates for the lead-in and the quotes of the Markdown writer, with the current text as defaults | S3 | the Markdown writer | writer keys | the existing Markdown outputs stay unchanged |
| S7 Obelos declares @3 and its slots with English defaults, keeps `reference_form`, and raises its pin | S5 | the two Obelos templates; the test `test_each_template_declares_the_contract`, whose expected contracts move from @2 and @1 to @3; the Metaplasmos pin of Obelos | the slot interface of the Obelos templates, versioned by the identifier of its declaration | The default output stays byte-identical to the output before the step. A French specification changes every word slot, and a misspelled slot is rejected. A value of the slot `evidence` leaves the lead word of the reference list unchanged, and a value of the slot `references_sentence` leaves the evidence unchanged. A French table of passage types prints "Théorème 2", and an unlisted identifier prints in words. Every bold label ends with its period inside the bold. |
| S8 Obelos documents the slots and their defaults in the CLI reference | S7 | the CLI reference of Obelos | documentation | a test compares the documented defaults with the declared ones |
| S9 Metaplasmos checks the contract of imported templates | S3 | the reader of records | a check of the reader | an imported file that declares another contract is rejected |

No specification of the Geonexus vault names an Obelos template, so no consumer changes with these steps. In the [Obelos tasks](../../TODO.md), the task `template-wording` tracks S7, and the task `template-wording-docs` tracks S8.

## Defects found during the review

- **Uncaught lookup errors in Metaplasmos:** when Metaplasmos renders a record, it catches `TemplateError`, `TypeError` and `ValueError`, but not `KeyError` or `LookupError`. Therefore, when a template formats an unknown field, the run ends in a traceback. Step S2 corrects it.
- **Lowered capitals in Obelos:** the filter `capitalize` printed the identifier `SVD-step` as "Svd step". Commit 3aee6da corrected it.
