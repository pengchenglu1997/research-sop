# Calibration study, step 6: writing it down

Job: How the study's outputs are written: the venue profile and its parameter table, the study evidence, the project report, and proposed skill amendments with their checks.

6. **Write it down.**
   - The venue profile, `<home>/venues/<venue>.md`,
     created from `<plugin>/shared/venue-profile-template.md`:
     fetched facts; the venue-tunable parameters table (one value column per splitter
     version, the running splitter first); the topic and design bar (data
     role, gap type, case, stake; the design floor and its typical scale; the not-required
     list); writing norms; free variables; sentence ceilings; practices not to copy; the
     history table, one row per project submission.
     The study's values follow
     `<plugin>/rules/decision-rights.md` D-PROFILEVALUE.
     Then fill the profile's `## Calibration status` block from this study's record, in
     the template's form (`tools/check_portability.py` checks it, rule `profile_status`).

     **Filling the parameter table.** Each key of the template (the rows of `<plugin>/shared/venue-profile-template.md`)
     takes its value from one output of this study, and the cell carries the value, its
     count n/N and the item it came from (the run in `study-<date>/metrics.json`, or the
     aspect and norm id in the verified digest), so a reader can find it:

     | Study output | Keys it fills | Cell |
     |---|---|---|
     | step 1, `calib_measure.py` (`--budget` later reads these back from the budget file) | `abstract_words`, `abstract_over40_max`, `body_over40_max`, `ird_over40_max`, `ird_over60_max`, `number_density_max`, `five_number_share_max`, `caption_words_max`, `abstract_numbers_per_sentence_max` (or the threshold of the title-and-abstract norm, where one is synthesized; compared by hand, not read back by `--budget`) | the maximum over the set, range and median in parentheses; the splitter string heads the column |
     | step 1, `disc_screen.py` | `discussion_screen` | the three figures and the budget object |
     | the fetched call and author kit (the fetch note) | `page_limit_basis`; `disclosure_location` (the stated policy); `essay_words` (the stated limit) | the quoted clause, URL and fetch date |
     | title-and-abstract synthesis, verified | `title_norms`, `abstract_scope_cap`, `term_budget` (terms in the abstract), `abstract_moves` | the norm's wording, n/N, item id |
     | Introduction synthesis (data venue: significance) | `intro_boundary_cap`, `contribution_labelling`; data venue: `uses_form` | as above |
     | Results-and-exhibits synthesis (data venue: description and exhibits) | `figure1_page`, `results_heading_form` (or the prose-length-and-structure synthesis, whichever counted heading form); data venue: `field_list`; the caption practice, beside the measured `caption_words_max` | as above |
     | Discussion-and-Limitations synthesis (data venue: ethics) | `limitations_form` | as above |
     | methods-and-transparency synthesis | `validity_subsection_position`, `checklist_answer_form`; `disclosure_location` (where the papers disclose) | as above |
     | prose-length-and-structure synthesis, with the measured section summary | `term_budget` (the gloss rule in the body), `required_sections`, `essay_words` (the measured body range) | as above |
     | topic-and-design pass: topic selection and study design syntheses | `deciding_filters`, `data_role_grades` | the filters; the grades under Topic and design bar |

     Where a norm applies to fewer papers than the set holds, the norm line and the cell give
     the denominator, each excluded paper with its reason, and both counts (for example
     5/5 applicable, 5/8 overall). A group-internal paper in the set (the user's own group or
     advisor; `<plugin>/rules/reference-library.md` §5) is counted both ways, with it and without it, and an
     item that reaches the threshold only with it is a check.

     A measured key whose role the venue's documents lack reads "not measured" with the
     reason (a data essay has no Results or Discussion; a web page has no page captions),
     and the Sentence ceilings block says which body figure stands in. A key that does not
     apply to the venue's paper type reads "n/a" with the reason (the five data-venue keys
     at a venue graded on papers; `checklist_answer_form` where there is no checklist). A
     key no output of this study covers reads "not measured", as the template says, never
     a value copied from another profile.
   - The study evidence, in
     `<home>/venues/<venue>/study-<date>/`: the set
     list with DOIs and text hashes, the calibration-paper metrics, the args, the fetch
     note, and digests made with
     `python <plugin>/scripts/digest_result.py --exclude-own all`
     (with `--leak-check <own clean text> --scrub` for the check below). Never
     manuscripts, own-paper text or quotes from own papers, because the folder travels to
     other projects and machines; before saving, grep it for a few distinctive sentences
     from each own draft and remove any hit.
   - The full report and inputs, own-paper measurements included, stay in the project's
     `outputs/reviews/`; the assistant lists what is uncommitted, and commits are made when
     the researcher asks (`<plugin>/rules/decision-rights.md` D-COMMIT).
   - Skill amendments are proposed (the `skill_amendments` of each verified aspect, as the
     digest prints them) and listed for one approval of the whole set
     (`<plugin>/rules/decision-rights.md` H8, D-AMEND); the approved ones are written by the
     reviewing session into the approved-amendments file, one row per approved amendment with its
     target file, final wording and evidence line (format in
     `<plugin>/skills/venue-review/workflows/README.md`, "The approved-amendments file");
     then the amendments are applied.
     - **A target that is a rule file** (every skill file except the venue profiles)
       is edited in its source under `<kit>/research-sop/` (never in the `<plugin>`
       copy) and reaches sessions through `python <kit>/tools/release.py`, run on the
       researcher's word (`<plugin>/rules/decision-rights.md` D-RELEASE).
     - **A venue profile** is data in `<home>/venues/`, edited in place.
     - **Each target's pre-amendment copy**, the `backup` that the verifier reads, is
       written to the project's `outputs/reviews/`, never beside the target. For a rule
       file it is `git show HEAD:<path>` run in `<kit>`.

     Independent
     checkers (fidelity, consistency, numbers) verify them against that file with
     `<plugin>/skills/venue-review/workflows/verify-amendments.js` before they count.
