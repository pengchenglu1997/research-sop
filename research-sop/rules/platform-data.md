# Platform data: the people behind the posts

Posts, profiles, reviews, comments and logs collected from a platform were written by people
who did not agree to be studied. "Public" says who could see a post, not what its author
expects to happen to it. This file holds what a project owes those people, from collection to
release. It adds to the human-participant protections planned at Phase 2
(`preregistration.md` §2) and to the access tiers (`identification-and-access.md`); it does not
replace an ethics review, and it decides nothing for one.

Who decides: every choice below is the researcher's, made with the ethics review where there is
one. The assistant raises each item, records the answer, and never writes that an item was
settled when it was not (`decision-rights.md`).

## 1. Before collection

- **Terms read, clause recorded.** Read the platform's terms for collection, storage,
  redistribution and use with third-party services, in full text, and record the clause and
  its date in the project. A terms summary, a blog post or another paper's practice is not the
  terms. Where the terms forbid what the design needs, the design changes or the researcher
  takes the decision in writing; the write-up never says the collection complied unless it did
  (`is-academic-writer`, venue statements).
- **Collect what the question needs.** Name the fields the analysis uses and collect those.
  Profile details, follower lists, images and free text beyond the question are left out, or
  collected with a written reason.
- **Who is in the data.** Name the communities the posts come from and ask whether they have
  reason to fear being studied: minors, health or sexuality communities, activists, people in
  places where speech is policed, groups that research has harmed before. A yes changes the
  design (aggregation, consent, omission), not only the ethics statement.
- **Context.** A small forum, a support group or a closed space is not a broadcast feed, even
  when anyone can read it. Record the space's own norms (rules pages, moderator statements)
  where they speak to research.
- **Ethics review.** Ask the review board, or the researcher's institution's equivalent,
  whether the project needs review; record the answer and its date. "Public data, exempt" is
  the board's answer to give, not the assistant's.

## 2. Handling

- **Storage.** Raw platform data stays out of a public or shared repository: in a private,
  access-controlled place, named in `RESEARCH_STATUS.md`. The project's `.gitignore` covers it
  before the first file arrives; the layout's place for it is `data/raw-private/`
  (`<plugin>/rules/project-layout.md` §3).
- **Pseudonymize early.** Handles and user ids are replaced by keyed codes before analysis,
  and the key is stored apart from the data. Free text is still identifying: a pseudonymized
  post can be searched back to its author.
- **Language models are a third party.** Sending posts to a hosted model API sends them to
  another company. Before the first call, check that the platform's terms, the ethics approval
  and the model provider's data terms (retention, training use) allow it, and record the
  check. Where they do not, use a local model, or send only what the terms allow. A model
  annotation of identifiable posts is itself platform data and is stored the same way.
- **Deletions.** A post deleted or made private after collection was withdrawn by its author.
  Before any release or quotation, re-check the posts that will appear where the platform
  allows a re-check; drop the withdrawn ones from what is released or quoted, and say in the
  write-up that this was done, or that it could not be done and why.

## 3. Writing and release

- **Quotation.** A verbatim quote of a public post can be searched back to its author. For
  each quoted post: ask consent, paraphrase it so that a search does not find it (and check
  that a search does not), or leave it out. A paraphrase stays faithful to what was said and is
  marked as a paraphrase. Quote a public figure's or an organisation's public statement as
  such; the protection is for ordinary users.
- **Small cells.** A table or figure that describes a handful of accounts can identify them.
  Aggregate, suppress small counts, or drop the detail; record the threshold used.
- **What is released.** Release what the terms and the ethics approval allow: often post ids
  for others to re-collect, never the raw text when the terms forbid it. The data statement
  says what was released, what was withheld and why (`is-academic-writer`, venue statements).
  A released id list is re-checked for deletions on the day of release.
- **Harm and benefit.** The write-up names the community the findings are about and what they
  could be used for against it, where that is a real risk.

## 4. What a gate checks

The Phase 2 gate asks for §1 and the model-API check of §2 as a `[user-attest]` row
(`gates/phase-2.md`); the Phase 6 gate, which the pre-submission gate grades, inspects §3 in
the draft (`gates/phase-6.md`). An item with no recorded answer is open, not passed.

## Further reading

The Association of Internet Researchers' *Internet Research: Ethical Guidelines 3.0* (2019),
https://aoir.org/reports/ethics3.pdf, is the field's common reference for these questions. It
is guidance for reasoning, not a checklist this file copies.
