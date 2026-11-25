# Citation check

Job: confirm that a work exists and supports what is said of it before it enters the survey.

## Existence

Look in the project's `Reference/` folder first. Then run the three query forms of `<plugin>/rules/literature-protocol.md` §4. Its UNVERIFIABLE row decides a work not found by them: it does not enter the survey. Confirm that a near match is the same work by comparing authors, year and venue. A preprint and a later article may differ in title and sample.

## Support

What the report says about a work decides what must be in hand (`<plugin>/rules/behaviour-rules.md`
rule 1; `<plugin>/rules/literature-protocol.md` §4):
- a content claim (a method, a number, a finding, a mechanism, or what the paper does *not* do) meets
  rule 1, with the quoted sentence's page or section kept with the card;
- a citation-level claim (the work exists; its topic, venue and year; that it belongs to a strand) may
  rest on metadata and is written at that level ("X studies Y", never "X finds Y");
- a search tool's summary is not an opened text, and an abstract page supports only what the abstract
  says, quoted and marked "abstract";
- a work that cannot be opened is marked COULD NOT OPEN and stays citation-level, whatever its
  abstract suggests.

Every sub-agent prompt that returns works or findings carries the same three lines and rule 1's
sub-agent clause.

## Grades

| Grade | Status of the work | May it be used |
|---|---|---|
| VERIFIED | exists; a content claim rests on a quoted, located sentence of the opened text, a citation-level claim on matching metadata | yes |
| MINOR | exists; small wording drift against the quoted sentence, or a metadata slip | yes, after correction |
| MAJOR | exists; the claim is not in the text at the level written | no, rewrite down or delete |
| UNVERIFIABLE | existence cannot be confirmed after three query forms | no |
| PAYWALL | exists; full text not opened (paywall, or COULD NOT OPEN) | citation-level statements only |

PAYWALL is this skill's name for the shared protocol's metadata-only state
(`<plugin>/rules/literature-protocol.md` §3, level L3); the grades otherwise follow its §4.

INCONCLUSIVE sits outside the five grades: the check could not run, so it says nothing about the work.
It is handled by the INCONCLUSIVE row of `<plugin>/rules/literature-protocol.md` §4 and, for a refused
fetch, by `<plugin>/rules/behaviour-rules.md` rule 6 (D-BLOCKED: its URL is listed in the delivery note).

## What stays out

Do not cite an unconfirmable work. The survey may show a bracketed `[unconfirmed: ...]` note where a source is lacking, since its reader is the researcher. Manuscript prose (written through `is-academic-writer`) may not, beyond that skill's four Draft flags.

## Signs of invention

- The DOI resolves to another work.
- The title fits the claim too neatly.
- The authors never wrote on the topic.
- The volume, pages and year disagree.

What follows a discovered invention is `<plugin>/rules/literature-protocol.md` §4.
