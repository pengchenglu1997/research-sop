# Venue check

Job: Fetch the venue's current facts and format authority, run the universal checklist and the length and ceiling checks, and report readiness.

**Fetch before asserting.** First the venue's current facts and its **format authority**,
fetched and cited as `<plugin>/shared/venue-requirements.md` says (fetch before asserting; format
authority, with its seed table), with the seeds in `<home>/venues/seeds.md`.

Universal checklist: abstract states RQ / method / finding / contribution within the word
limit with real numbers; contributions explicit and traced; Related Work covers the venue's
own recent literature; methods replicable as written; limitations specific; conclusion adds
nothing new; references in venue style; anonymization complete (names, acknowledgments, repo
links, PDF metadata; scan per `anonymize-secrets-repro.md`); data/code availability statement;
AI-use disclosure worded per the venue. Computational papers add: dataset size / window /
source / access documented; preprocessing decisions stated; effect sizes not just p-values;
LLM-as-instrument papers report model versions, temperature, prompt release
(`section-methods.md`, Data & Method move 4), calibration against gold. Exhibits pass `figure-audit.md`.

Section lengths: run `python "<plugin>/scripts/section_lengths.py"
<draft> --budget outputs/section_budget_<venue>.json` (build the budget first per
`<plugin>/shared/budget-file.md` if it does not exist) and include the section | budget | actual |
ratio table; outside ±25% is ⚠️ with where the words go or come from; over the kit's
limit is ❌; a prescribed section missing or an unprescribed one present takes the grade
`budget-allocate-and-check.md` §3 assigns from the venue's calibration set (❌ only where that section says
CRITICAL). Sentence shares against the budget file's
ceilings come from `python "<plugin>/scripts/sentence_metrics.py"`
(`budget-allocate-and-check.md` §3).

Output: a readiness report with ✅ / ⚠️ / ❌ per item and one-line actions, ending with a
verdict (ready / one to two days / major revision) that matches the ❌ count.
