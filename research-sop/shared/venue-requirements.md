# Venue requirements: profiles, fetching and the format authority

Job: How venue facts are handled: the per-venue profile, deadlines as arithmetic, fetching before asserting, the kit against published practice, the citation-style default, and the format authority with its seed table.

> **Per-venue profiles.** `<home>/venues/seeds.md` is the seed. A venue the user actually
> targets gets its own accumulating profile at `<home>/venues/<venue-slug>.md`, created
> by copying `<plugin>/shared/venue-profile-template.md`
> (a profile of another venue shows the structure; do not copy its values, history or project notes),
> written the first time it is checked and updated on every later fetch: CFP facts with
> URL and date, the format authority and its kit, the review form and scale, scope
> exclusions, the venue-tunable parameters, the calibration set and section budget derived
> for it, past submissions and their outcomes (each row tagged with its project), and
> anything learned from a real review round. Until a profile exists the venue is
> "uncalibrated" (`<plugin>/rules/venue-calibration.md`). A
> profile that exists is read *after* the current-cycle fetch, never instead of it: it
> carries what does not change year to year (the reader, the framing that works, the
> editor's habits) while the fetch carries what does.
>
> **Deadlines are arithmetic, never assertions** (`<plugin>/rules/sop/cross-cutting.md`
> group 7), notification dates included when a career event depends on them.

> **Fetch before asserting; the seed is not a source.** The rule is
> `<plugin>/rules/sop/cross-cutting.md` group 7 ("Venue facts are fetched, never
> recalled"); here it reads: before any venue judgment, fetch the current CFP or author guidelines and, for a journal, the current
> aims-and-scope page with `WebFetch` (load via `ToolSearch` `select:WebSearch,WebFetch`;
> procedure and bot-wall fallbacks in
> `<plugin>/shared/retrieval-tools.md` §1 and
> `<plugin>/shared/venue-reconnaissance.md` §2), and cite the URL and
> fetch date. Every venue fact in an output carries "verified <URL>, <date>" or is marked
> ⚠️ unverified; a venue fact from memory, from the seeds or from this unit alone is never
> presented as current, and if the fetch fails, say so and mark the fact unverified. Per the research SOP (Phase 0 and Phase 1), read the
> exclusion policy at framing time, and choose by notification-date arithmetic when a
> career event depends on the outcome.
> Two things to verify for every venue now: (1) the **AI-use disclosure policy** (ACM, Wiley,
> AAAI, and most DH journals have one; the wording of the disclosure goes in the methods or
> acknowledgments per their rule); (2) the **desk-reject / scope exclusions** (SOP Phase 1:
> read them at framing time, not at submission time).
>
> **The kit is the authority; published practice shows which clauses are enforced.** Which
> clauses are hard and how the others are graded against the venue's recent papers is the
> format check of a submission package (`is-academic-writer`, Submission package).
>
> Citation style default for paper prose: **author-date** (APA or Chicago author-date) for
> journals and iSchool venues; ACM numeric for CHI/CSCW/JCDL/FAccT; AAAI numeric for ICWSM.
> When unknown, write `(Author Year)` and convert at the venue check.
>
> **Format authority.** A venue's CFP usually delegates formatting to its parent
> publisher's author kit, and that kit, not the CFP or memory, is the source for the template
> version, page or word budget and what counts toward it, citation and reference style,
> figure specifications (column width, minimum font size after scaling, file formats, colour
> and greyscale, caption placement, whether figures count toward the page budget),
> anonymization rules, supplementary-material policy, and the camera-ready checklist; the CFP
> decides deadlines, tracks and scope. When fetching a venue, follow the CFP's link to the
> author kit and fetch that too, this cycle; every formatting statement in a venue check,
> figure audit, or submission package cites the kit's URL and fetch date. Seeds (verify each
> cycle):
>
> | Venue | Format authority (seed) | Reference style (seed) |
> |---|---|---|
> | ICWSM | AAAI Author Kit (AAAI Press style, current year) | AAAI |
> | CHI, CSCW (PACM HCI), FAccT, JCDL | ACM Primary Article Template (`acmart`) and ACM Reference Format | ACM numeric |
> | ICIS, MISQ | AIS conference template / MISQ style guide | AIS (APA-like) |
> | JASIST | Wiley author guidelines for JASIST | APA 7 |
> | ASIS&T AM | ASIS&T proceedings template (Word) | APA 7 |
> | CHR | the ACH LaTeX template (2027 call, fetched 2026-10-23) | per the ACH template |
> | ARR and the ACL-family conferences | the official ACL style files | ACL (per the style files) |
> | JCA | the journal's own submission template on its Janeway site | Chicago author-date |
> | JOHD | Ubiquity Press data-paper template | APA |
> | Post45 DC | the Collective's data-essay guidelines | not recorded; fetch it |

## Submission preconditions

Read the venue's submission preconditions from its profile's Fetched facts
(`submission_preconditions`) or its fetched pages: a reviewing or service duty, who
qualifies for it, author quotas, required author profiles. Check each against the
authors as the researcher profile records them. A precondition no author can meet is
MAJOR until a named person meets it; record who, or that no one does yet.
