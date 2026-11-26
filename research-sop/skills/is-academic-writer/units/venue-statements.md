# Statements and cover letter

Job: The statements a venue asks for (availability, AI use, CRediT, ethics, conflicts, checklists) and a journal cover letter.

## 1. Statements the venue asks for

Fetch the venue's current author guidelines first (URL + date); then write, in the
venue's wording where it prescribes one:

- **Data and code availability**: what is released, where (DOI), under which license;
  what is withheld and why; how to request it.
- **AI-use disclosure**: which tools, for what (language polishing; evidence
  adjudication; code); what they were never used for (generating findings, identifiers
  from memory, citations); placed where the venue says (venue profile §param
  disclosure_location). Where the required place is absent from a review copy (an
  acknowledgements section the anonymous copy drops), use the review-copy placement the
  profile records; where it records none, fetch the venue's review-copy rule, and mark the
  placement unverified until it is fetched. Match the venue's policy
  categories exactly. Name each model per task (drafting help, judging, coding, panel
  simulation) from the run records (configuration files, logs, judge outputs), never from
  memory; where one task used two models, name both and which part each did. The wording
  is the researcher's (decision-rights H3, D-WORDING).
- In every statement, a verified fact is written and the sentence stops there ("Claude
  Sonnet, July 2026"); a clause about what the records lack ("its exact version was not
  recorded") is not added. The gap goes in the trace or the notes, and nothing is claimed
  beyond the record.
- **CRediT contribution statement**: one line per author with the CRediT roles.
- **Ethics / IRB**: status and number, or the reason none was required (public
  aggregate data, no human subjects). For data collected from a platform whose terms
  restrict collection, state what was collected, how, and what is released or withheld.
  Never write that the collection complied with the terms unless the terms were read and
  it did; when the author prefers not to discuss the terms, the statement keeps to those
  facts and asserts nothing about compliance. With human participants, the statement (or
  the Method) also gives: how consent was obtained; the pay, per participant or per hour,
  and how it was judged fair for the participants' location; the protections for any
  vulnerable group; for crowd work, the quality checks and how excluded workers were
  treated and paid; and for quoted public posts, how a quotation was kept from being
  searched back to its author (paraphrase, consent, or omission; `<plugin>/rules/platform-data.md` §3). The full list planned at
  Phase 2 is `<plugin>/rules/preregistration.md` §2, Human participants.
- **Conflicts of interest**: including an editor at the venue who is a co-author or
  advisor.
- **Paper or reproducibility checklist**: answer in the form the checklist asks for
  (venue profile §param checklist_answer_form). Where it asks only for Yes, No or NA,
  answer each item that way, plus a section pointer and at most one clause of fact; where
  its own instructions ask for a written justification, follow them and keep each to the
  fact asked for. Give the fact where the item asks for one: compute, licence, release,
  error bars, misclassification cost. Do not restate the
  contribution, the claim or the design logic in the checklist; each restatement is one
  more declaration surface to sweep whenever a claim changes (`review-argument-ledgers.md`,
  declaration-surface consistency). Answer truthfully, not tersely for its own sake: a
  study that tests hypotheses answers Yes with pointers, even where published checklists
  at the venue answer that block NA. Check every pointer against the built PDF.
- **Statements and checklists do not travel.** They are written for one venue: a
  resubmission elsewhere carries the new venue's statements and drops the old venue's
  checklist (venue profile §param `checklist_answer_form`). Before deleting the old
  checklist, list every fact that appears only there (compute, gold accuracy, agreement
  figures, misuse reasoning) and re-home each word for word in the body, an appendix or a
  statement the new venue asks for; then sweep every pointer to the deleted checklist.

## 2. Cover letter (journals; short)

Four paragraphs, under 300 words: what the paper shows (one sentence of finding, not
topic); why this journal (name the recent papers in the venue it speaks to, with a
sentence each); what is new relative to the closest work, including the group's own;
compliance lines (original, not under review elsewhere, statements included, suggested
or excluded reviewers if the venue allows). No superlatives; the claim-inflation list
applies here too.
