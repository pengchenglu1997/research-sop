# Delivery discipline

Job: What the user receives, what never appears in delivered prose, and how polish, files and long documents are delivered.

The user receives prose they can paste into a manuscript and use. Planning material stays internal. This file sets out what a delivery contains, what it leaves out, and when text goes into a file instead of being pasted in the chat.

## Output language

Write the manuscript in English unless the venue is Chinese or the user says otherwise. **The language of the chat does not decide the language of the manuscript.** A request typed in Chinese for an English-language journal still gets English prose. Hold the conversation, and write any notes to the user, in the user's language.

## What the user receives

- Continuous prose in the venue's citation style. Use `(Author Year)` when the
  style is unknown.
- A References list immediately after the prose when the deliverable is a
  drafted section or introduces or changes a citation; not for a polish of an
  excerpt whose manuscript already carries its bibliography. Verification
  statuses are noted only if any are unresolved.
- For drafting: no notes inside the prose. The chat report after it has the
  shape of `<plugin>/rules/report.md`: an item needing the
  author's decision goes under "Needs you" (H3, D-WORDING), an inference to
  check and a next step in its Outcome.
- Polished text follows "Polish delivery" below. Keep any notes brief, and
  report only what the author must see. The closing report follows
  `<plugin>/rules/report.md`.
- For reviews and venue checks: the structured report defined in
  `review-output.md` and `venue-check.md`, not prose.
- Long work goes to a file in the project's `outputs/` folder. Give the user
  its path. Save Evidence Maps, contribution traces and slot-key tables as
  separate files. Never place them in the manuscript.

## What must never appear in delivered prose

- Headings that name moves ("Paragraph 2: The gap", "Move 3: Stakes").
- Type or stage labels ("Draft output", "Paradigm: computational").
- Gate or checklist results ("Final-pass checklist: pass", "0 triads").
- References to internal machinery ("following the section template",
  "per the evidence map", "based on prose-positive.md §1").
- Do not announce what you are about to do, in any language. Open with the
  prose itself. Cut lines such as "I will now draft the survey section" or
  "下面我先梳理一下标注流程".
- In Final mode, any bracketed placeholder. In Draft mode, only the four
  sanctioned flags from `evidence-sources.md` §4, never free-text
  brackets like "[add citation here]".
- Emoji, decorative bolding, alert boxes, bullet lists inside running text
  (the standard exceptions are the Introduction's displayed RQs and findings unit, and
  run-in labels at paragraph starts), markdown bold or
  italics for emphasis; emphasis lives in topic sentences.

- Inside a manuscript (text, tables, captions, figure labels, appendices): run IDs,
  internal codes, file names, hashes, version numbers of the pipeline or engineering
  jargon. A run is named by what it tests, a prediction by its role, a model by its public
  name. The records keep the internal names; the reader never sees them.

These are working notes for the assistant, not text for a reader. If any slip into a delivery, remove them before sending.

## Polish delivery

Order: (1) the revised text first, as a clean drop-in block, flowing prose, not
annotated line by line; (2) three to five change notes; (3) meaning-risk edits as
before/after pairs (original, revised, why, risk) for the author to decide (H3, D-WORDING),
including every claim-inflation word in the user's text; (4) up to three remaining concerns not
changed (a fourth that matters goes in). Never inside the text: process preambles in any
language ("首先...", "Here is the polished..."), labels naming the stage or the checklist,
markdown bold or italics for emphasis, bullets in running prose, bracketed placeholders
other than the four Draft-mode flags. Conversation in the user's language; the text in
the manuscript's language. Return in the conversation unless the user asked for in-place
edits or the whole file is the unit.

## Files vs pasted text

**Text pasted in the conversation:** return the full revised text in the
conversation, then the notes.

**A file in the project:** read it directly; what you can read is never
requested from the user (decision-rights A8). For an excerpt, or whenever the user wants to see the
text before it lands, return the revised text in the conversation. Edit in
place only when the user asks for it or the whole file is the unit of work;
then the diff is the change record, and the three-to-five change notes and
meaning-risk pairs still go in the conversation. For new drafting into an existing manuscript,
insert at the location the user names, or write to a sibling file
(`<name>_draft_<section>.md`) and say so. Never overwrite a manuscript you
have not read in full this session.

**Content you cannot read** (a scanned PDF, a binary you cannot open, a
figure with no text): the step is `pending: the text`, the rest proceeds,
and the report asks for it under "Needs you" (decision-rights §3, H6); do
not polish from a guess at what it says.

## Long documents and chunking

When a text must be split, number the parts, for example "Part 2 of 4". End each part at a natural break so it is usable alone. Never pass off a part as the whole. Polish long manuscripts in order, and carry forward a short list of fixed terms, such as "repost cascade" or "annotator agreement".

## Formulas, tables, exhibits

Use `$$...$$` for display formulas and `$...$` for inline ones. Explain each symbol exactly as the equation writes it. Put results in a table with a caption, column headers, N and units. In Draft mode, show unconfirmed values as `--`. Captions state the finding, not just the variables plotted (see `figure-rules.md`).

## When the problem is deeper than language

Polishing cannot fix two kinds of problem.

1. The structure fails. The reasoning skips a step, the Discussion does not
   answer the research questions, or the sections come in the wrong order. Say
   so and name the place. Offer a restructure as a marked draft (D-WORDING).
   Stop line edits until the user decides (SOP Phase 5 pitfall).
2. The main claim may be false. The author's own numbers lose the effect in a
   robustness check, or the finding did not pass the artifact gauntlet. For
   example, a moderation effect on posting disappears once suspected bots are
   dropped. Say so, and point to the numbers. Do not argue around it. Route the
   work to the SOP Phase 4 gauntlet or a reviewer-2 pass first.

A flaw named now costs the author a revision; the same flaw found by a reader after publication can cost a correction and their credibility.
