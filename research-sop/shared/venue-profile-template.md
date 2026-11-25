# <Venue name> (<conference | journal | data venue>)

> Copy this file to `<home>/venues/<venue>.md` to start a profile. A profile of another venue shows the structure:
> never copy its values, history or project notes.

## Calibration status

<!-- The one home of this venue's calibration status
(`<plugin>/rules/venue-calibration.md`). Every value comes from
this profile's own study record (§Calibration, "The study", and the study folder); a value
the record does not give reads "not recorded". A pass run without the full workflow reads
`partial <date>` and does not count toward the status. The block is the profile's first
section and holds only these lines. Update it in the same step as the study. A project
names this profile in project profile §venue_profiles and does not copy the status. -->

- status: <calibrated (both passes run) | partial (one pass run) | uncalibrated (neither)>
- topic-design pass: <YYYY-MM-DD | partial YYYY-MM-DD | not run>
- writing pass: <YYYY-MM-DD | partial YYYY-MM-DD | not run>
- papers read: <n | not recorded>
- facts fetched: <YYYY-MM-DD | not recorded>
- study record: <`<venue>/study-YYYY-MM-DD/` | none>
- run mode: <headless | in-session, memory inherited | not recorded>
- open gaps: <the record's limits that bear on use, "; " between them | none>

## Fetched facts (re-fetch every cycle; never answer from this file alone)
- Scope / aims: <one line> — <URL>, fetched YYYY-MM-DD
- Tracks: <...>
- Scope exclusions / desk-reject policy: <quote the line> — <URL>, fetched
- Deadline → notification (or rolling): <...> — <URL>, fetched
- Format authority (parent publisher's author kit): <name> — <URL>, fetched
- Length limit and what counts: <...>
- Reference style: <...>
- Review model: <double-anonymous / single / open>; rounds: <...>
- Review form and scale: <the venue's row of `<home>/venues/forms.md`, or the form in full here> — <URL>, fetched
- AI-use policy: <...> — <URL>, fetched
- Submission preconditions: <reviewing or service duty, who qualifies, author quotas, required author profiles; "none found" after reading the call and the review pool's pages> — <URL>, fetched
- Data / code policy: <...> — <URL>, fetched

## Stable knowledge (what does not change yearly)
- Who reads it: <the reviewer pool, in one line>
- Framing that works here: <...>
- Framing that fails here: <...>
- Editors / ACs relevant to the project, and any conflict to declare: <...>
- Framing absent from every calibration paper (no rejected papers were read, so this is
  not shown to cause rejection): <...>
- Criticisms reviewers are told not to treat as weaknesses, and problems they are told to
  look for: <from the venue's reviewer guidelines, fetched with its date, or "none
  published" once the guidelines were read>
- Venue-check flags (the venue check): <the norms whose absence is MAJOR here, with their counts;
  severity as the venue check grades a missed bar>

## Venue-tunable parameters

Rule text in the skills cites these as "venue profile §param <key>". Fill each value from
the calibration below and give its count and section. Write "not measured" when the study
did not cover a key, and "free variable" when the calibration found no norm.

The measured keys carry one value column per measuring-tool version, headed with the
tool and its `textsplit.SPLITTER_VERSION` string and the date, because numbers from two
splitter versions are never compared (a budget's `ceilings` block names its `splitter`,
and the scripts grade nothing against another). A profile built with the shipped tools
has one column; a second appears only when the tools change and the set is re-measured
whole, and the column for the running splitter comes first, so that the value a reader
copies by habit is the one the tools compare with. Write each measured cell so that
`sentence_metrics.parse_ceiling` reads it: the
ceiling number first, then at most one parenthetical (`.124 (maximum <paper>)`; `262
(range 138–262, median 200)`); a value that is reported but never graded carries the
word "descriptive". A key no tool measures reads "not measured" in every tool column.

| Key | Value, <tool: textsplit x.y (date)> | Source / count |
|---|---|---|
| `abstract_words` | <maximum (range lo–hi, median m) of the calibration abstracts> | <n/N; section; any house drafting target, marked as tighter than the venue maximum> |
| `abstract_over40_max` | <most sentences over 40 words in an abstract> | |
| `body_over40_max` | <highest share of body sentences over 40 words> | <n/N; what bounded the body (detected sections, marks); the run in study-<date>/metrics.json> |
| `ird_over40_max` | <same, Introduction, Results and Discussion pooled> | <n/N; marks or detected; the run> |
| `ird_over60_max` | <same pool, sentences over 60 words> | <n/N; marks or detected; the run> |
| `term_budget` | <most terms of art in the abstract; gloss rule in the body> | |
| `number_density_max` | <highest numbers per Results sentence (range lo–hi)> | <n/N; the Results text, mask and filter (Sentence ceilings, below); graded or descriptive, decided once there> |
| `five_number_share_max` | <highest share of Results sentences with five or more numbers (range lo–hi)> | <n/N; the same text and mask> |
| `caption_words_max` | <figure n (count at or under it, median); table n (median, maximum)> | |
| `intro_boundary_cap` | <most boundary statements and status words in the Introduction> | |
| `abstract_scope_cap` | <most scope or boundary phrases in the abstract> | |
| `abstract_numbers_per_sentence_max` | <highest abstract mean of digit-numbers per sentence (digit-numbers divided by sentences) across the set, or the norm's threshold, with n/N and median> | <n/N; item id> |
| `section_number_load` | <abstract number mentions: range, median and the count at or under a stated value; highest mentions per 100 words and unit counts per 100 sentences in the Introduction, Results, Discussion and Conclusion> | <n/N per section; sentence_metrics `number_mentions`, `mentions_per100w`, `unit_counts_per100s`; a check, a miss is MINOR> |
| `title_norms` | <length; form> | |
| `discussion_screen` | <status terms; negation and calibrated-verb rates per 100 words; the budget object {"status_max": n, "neg_per100_max": n, "hedge_per100_min": n}, which sits at the top level of the budget file beside `ceilings`, never inside it (`disc_screen.py --budget` reads it there)> | |
| `contribution_labelling` | <whether findings are labelled by contribution type> | |
| `findings_magnitude` | <whether the abstract and the Introduction's findings unit state a magnitude: n/N each> | <n/N; section> |
| `validity_subsection_position` | <where validity and attrition accounting sits> | |
| `limitations_form` | <one home or several; form; length> | |
| `checklist_answer_form` | <answer form and length, or n/a when there is no checklist> | |
| `page_limit_basis` | <limit and what counts: pages with or without references, or words> | <kit URL, fetched> |
| `disclosure_location` | <where AI-use and other required disclosures go, in review and final copies> | <URL, fetched> |
| `figure1_page` | <norm, or free variable> | |
| `results_heading_form` | <what Results subsection headings state: the finding, the question, or a topic with claims in run-in heads> | <n/N; item id> |
| `deciding_filters` | <the worth-doing and doable filters that decide most cases here> | |
| `data_role_grades` | <pointer to the grades under Topic and design bar, or n/a when the venue has no data-scope clause> | |
| `abstract_moves` | <data venue only: "contents" (dataset as subject, unit, span, size; no stake or finding) or "findings"; else omit> | <n/N> |
| `essay_words` | <data venue only: the stated limit and the measured body-prose range> | |
| `required_sections` | <data venue only: which prescribed headings the calibration set carries unanimously, and the severity of a missing one> | <n/N per heading> |
| `field_list` | <data venue only: in-essay field list or separate codebook; what each entry carries> | <n/N> |
| `uses_form` | <data venue only: where the uses sit and in what form> | <n/N> |

## Calibration
Built by the full calibration study (`venue-review` calibrate mode; the research SOP's cross-cutting practice "Venue calibration, every paper").

### The study
- Built YYYY-MM-DD for <project>. Evidence: `venues/<venue>/study-<date>/` beside this
  file (set list with DOIs and text hashes, calibration-paper metrics, args, fetch note;
  never manuscripts or own-paper text).
- Provenance: <absolute project path, branch, commit> of the full inputs.
- The papers: <key: one line each; file name>. DOIs: in `study-<date>/set.md`.
- Limits, including any widening of the 24-month window and its reason, and whether the
  set was chosen for closeness to one project's domain.

### Norms (threshold: at least two-thirds of the applicable papers, rounded down; an item that reaches it only with a borderline paper is a check)
- Title and abstract; Introduction; Results; Discussion, Limitations and Conclusion;
  Transparency: <norm (n/N)>.

### Topic and design bar
- Topic: data role and its Green/Yellow/Red grades (the single definition the worth-doing filter of an idea
  evaluation reads; n/a when the
  venue has no data-scope clause); gap type; case; reason for the case; stake.
- Design: the floor (clear each item); typical scale, not a bar; not required.
- Weaknesses that still got through (how low the floor is, not what to copy).

### Free variables (cannot ground "below the bar")

### Sentence ceilings for the budget file
<the tool and `textsplit.SPLITTER_VERSION` that measured them, the date, and the block of
study-<date>/metrics.json they come from; which column the Phase 5 and 6 gate rows and
the audit grade against when there is more than one; how number density was measured
(the Results text, the mask, what the prose filter drops) so a re-measure reproduces it;
whether the draft is measured on its built PDF or its clean text, matching the study>

Budget-file lines, in the form the scripts read (the number alone, or the number first
and one parenthetical; "descriptive" for a value reported but never graded; a `<param>`
placeholder or prose such as "at most one" is INVALID with exit 2). The
`discussion_screen` object is a top-level sibling of `ceilings`, never nested inside it:
`disc_screen.py --budget` reads it there and nowhere else (`<plugin>/shared/budget-file.md`):

```json
"ceilings": {"from": "venues/<venue>.md, YYYY-MM-DD", "splitter": "<textsplit.SPLITTER_VERSION>",
             "abstract_over40_max": <n>, "body_over40_max": <share>,
             "ird_over40_max": <share>, "ird_over60_max": <share>,
             "number_density_max": <n>, "five_number_share_max": <share>},
"discussion_screen": {"status_max": <n>, "neg_per100_max": <n>, "hedge_per100_min": <n>}
```

### Practices not to copy

<accepted papers do these, but copying them would weaken the paper being written>

### Budget and bar notes

- Section budget: per project, built from the parameters and ceilings above into that
  project's `outputs/section_budget_<venue>.json` (`<plugin>/shared/budget-file.md`); first built
  for <project>, YYYY-MM-DD.
- Venue bar notes: <the axes where this venue is strict, and where it is free>

## Best papers
Built by the calibration study's best-papers read (`venue-review` calibrate mode). Moves here are
advice, never grades and never a numeric bar.
- Set: <best-paper and honourable-mention papers, last two award years: key, one line each>
- Date: <YYYY-MM-DD read>
- Shared moves (all papers; candidates): <...>
- Patterns (most papers): <...>
- Parameters (the rest): <...>
- Moves that became norms (also at the norm threshold in the accepted set): <...>

## History
| Date | Project | Paper | Outcome | What the reviews taught us |
|---|---|---|---|---|
