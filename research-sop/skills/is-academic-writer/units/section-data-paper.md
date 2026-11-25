# Data paper (SOP Track D: Post45 DC, JOHD, Scientific Data)

Job: The moves of a data essay, from significance and uses to licensing and versioning.

The deliverable is a dataset plus a descriptive essay; findings are optional, validation is
not. Reverse-engineer the venue first (SOP Track D): its section names and order win over
these moves, and a calibrated data venue's profile decides where each move sits (venue
profile §param `required_sections`, `field_list`, `uses_form`, `abstract_moves`,
`limitations_form`). Where a move below
says "the profile's Norms" or "Topic and design bar", the count is read in the
venue's own profile. The compliance table that Track D's first
item asks for, and the owner of each other Track D artifact, are in
`<plugin>/skills/is-academic-writer/units/data-paper.md`; build the table before
drafting, because the section order and the field list follow its rows.

Moves, in the order most data venues expect:

1. **Significance and context**: what the dataset measures, who has needed it, and the
   nearest existing dataset named with its coverage, era, fields, and liveness — the
   "complement, not duplicate" argument must be arguable in one glance (a comparison table
   built before writing). Cite the scholarship that makes the object matter, each central
   citation carrying a claim, as Introduction move 2 does (the profile's Norms,
   Significance; a "check" there stays a check). Where the
   venue's own datasets already reuse the nearest dataset, say so, and say what they had to
   leave out because of its limits, from their opened essays or data tables: that is the
   most concrete evidence of overlap and of need
   (`<plugin>/shared/closest-work.md`). Grade each
   differentiator by whether the venue's published essays credit it; where none counts
   ongoing collection as a contribution (the profile's Topic and design bar, gap type),
   liveness is a conditional plan under Versioning, not a claim here.
2. **Uses**: three to five concrete questions the dataset can answer, placed where the
   venue's essays put them (venue profile §param `uses_form`). A venue whose call asks for
   uses under Significance expects them before Collection, at the end of Significance or
   under their own heading, written as direct questions after a one-line lead-in (§param
   `uses_form` gives the venue's count and number of questions), never as a list of
   disciplines. Naming the join each
   question enables is a house habit, useful where the data link; no venue's norm asks it.
3. **Collection and creation**: source, access route, window, the pipeline stage by stage
   (input → operation → output → quality gate), and the source's own quirks the pipeline
   detects (backfill, duplicates, dead endpoints). Archive of raw responses named as the
   source of truth. Four sentences this move owes:
   - *The boundary.* What the source published that the dataset leaves out, next to the
     coverage claim (the generic Data move's "exclusions each with a reason"; the
     profile's Norms, Collection). Any "complete" or "all" in the title or in Significance needs it. A window set by
     the access route (an API's first available week) rather than by the source says so and
     names the dataset that covers the rest.
   - *The dates.* When the harvest or keying ran, and the snapshot date or version of every
     external source the enrichment read (bulk dump, cached API responses, SPARQL endpoint,
     third-party corpus). Coverage years say what the data cover; collection dates say
     whether a re-run can reproduce the deposit. Read them from logs or file metadata,
     never from memory.
   - *The deciders.* Every judgment call has a person ("we chose", "the authors",
     "researcher judgment"), with the reason and, where one exists, the rejected alternative
     in the same sentence; a pipeline is the instrument, not the agent (the profile's
     Norms, Collection).
   - *The hands.* Who did each part of the human work, including anyone not on the byline,
     and how they were compensated where the call asks (answer it every time, even where
     the profile lists it as a free variable).
4. **Enrichment and linkage** (when the dataset links external identifiers): per identifier
   family, the sources (openly licensed only for publishable identifiers), the adjudication
   policy (agreement thresholds, blanked rather than guessed), and the confidence flags.
5. **Validation**: cross-validation against an independently built overlap (cell-level
   agreement with the disagreements explained), measured precision from a stratified
   sample with human sign-off, weighted by the dataset's use where one exists, and
   clustering checks at the unit the identifiers name (e.g., account or person in a
   platform dataset); every number with its N and CI.
6. **Structure and codebook**: tables, keys, uniqueness caveats, missing-value semantics per
   column, coverage asymmetries with their structural causes (e.g., in a
   petition archive, no signer location before the form asked for it), and, where identifiers are
   linked, the level each one names (account or person, for users). Where the venue's template
   asks for each column or its essays carry an in-essay field list (venue profile §param
   `field_list`), print the list in
   the essay: one entry per column of the main table, under the column name exactly as in
   the file's header, giving what one value is; where it comes from (reported by the source,
   derived by the build, or matched from a named enrichment source); its values or
   encoding; its missing-value marker with every meaning that marker can carry; one real
   value for any edge-case rule; and its caveat in one clause inside the entry. A repeated
   column block may take one collective entry; derived or secondary tables get one sentence
   each on what a row is and what they add. A pointer to a deposited codebook supplements
   the list and never replaces it. Before release, check every column and file the essay
   names against the deposit's header rows and file listing; a promised column or file that
   is absent is a defect.
7. **Ethical considerations** (its own section where the venue heads one, in the place
   §param `required_sections` gives): open on this dataset or its own source (its status, provenance or
   inherited bias), never on a pointer to another dataset's essay. Tell users how the data
   may be read (aggregate patterns; not definitive; not a comprehensive map). Where the
   dataset holds or links identity attributes of real people (gender, race, nationality,
   birth year), name them as sensitive and not definitive for any individual. Declare in one
   sentence what the data do and do not contain (confidential or licensed content).
   Limitations sit with the rule they bound unless the venue heads them (venue profile
   §param `limitations_form`).
8. **Licensing and versioning**: what is bare fact vs copyrighted vs ToS-bound and, for a
   source reached under a contract, the clause that lets the venue's licence be granted
   (SOP Track D); the frozen release with checksums; the update policy, written as a plan
   with its condition, not as a feature; precise AI-assistance disclosure (e.g., where
   models help link identifiers: they adjudicate retrieved evidence and never emit
   identifiers from memory), placed where the venue profile puts it (§param
   `disclosure_location`). No Conclusion follows where the venue's essays end on their last
   required section ("## Conclusion" below).

Anti-patterns: a research paper wearing a data-paper coat (findings crowding out
validation); coverage stated without denominators; "we cleaned the data" without the
rules; identifiers whose license was never checked; column meanings deferred to a codebook
the reader never opens; a "live" feature claimed while the pipeline is stopped.
