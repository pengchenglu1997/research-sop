# Section budget: allocation, seeds and checks

Job: The budget file, the seed shares used when no calibration exists, and the length and ceiling checks with their severities.

## 1. Allocation and the budget file

Write `outputs/section_budget_<venue>.json` in the form of `<plugin>/shared/budget-file.md`.
The budget belongs to the project; the venue profile holds only the parameters it is built
from. Exhibits are budgeted as page-equivalent words (measured from the calibration papers'
figure density, or the §2 seed) and subtracted from the total before allocating prose. Rates
for a two-column template: a single-column exhibit costs roughly 250 to 400 words, a
full-width one about twice that; every exhibit must buy more than it costs, and the exhibit
ledger in `exhibit-design.md` §2 is where that is argued. A paper whose exhibit budget has
squeezed the discussion has traded away the section that carries the score. A section may
exceed its median share only with a note naming the section that gives the words up; the
budget is copied into the claim placement map, one number per section.

## 2. Seeds (fallbacks when no calibration set exists; verify each cycle)

Pages-to-words, prose only, after subtracting exhibits: AAAI two-column ≈ 800–900 words
per page; ACM two-column (`acmart` sigconf) ≈ 900–1,000; ACM single-column (PACM HCI)
≈ 550–650; journal single-column double-spaced (Wiley, AIS) ≈ 300–350; CEUR-WS ≈ 500.

Default shares by paper type, body prose only:

| Role | Empirical, conference (ICWSM, CHI, CSCW, FAccT) | Empirical, journal (JASIST, JCA, MISQ) | Data paper at a venue without a writing pass (e.g. JOHD, JCA data set) | Method / measurement paper |
|---|---|---|---|---|
| Intro | 12% | 10% | 10% (significance and context) | 12% |
| Related work / theory | 12% | 20–25% | 5% (nearest datasets) | 10% |
| Data and method | 26% | 20% | 45% (collection, creation, enrichment) | 35% |
| Results | 28% | 22% | 20% (validation) | 25% (evaluation) |
| Discussion + limitations | 18% | 20% | 10% (limitations, licensing, versioning) | 12% |
| Conclusion | 4% | 3% | 0–3% | 4% |
| Structure and codebook | — | — | 10% | — |
| Use cases | — | — | 5–10% | — |

A venue whose profile records a writing pass takes no seed: its profile's §Budget and bar
notes gives the measured shares. A data venue's profile may have no Results or
Discussion role, and a role whose measured share varies widely is a free variable.

Venue-prescribed structures override the table: a data journal with fixed headings and a
fixed length (JOHD; fetch its author guidelines), a data essay in a venue's
fixed sections (venue profile §param `essay_words` and `required_sections`), a
conference word limit (CHR; its entry in `<home>/venues/seeds.md`), and any journal with a stated
abstract limit. Where the
author kit states a limit, the kit wins over both table and calibration.

## 3. Checking, and when

**Re-measure at the end of every revision round, not only before drafting and at the venue check.**
Length drifts one sentence at a time and nobody notices the crossing: an abstract went from
340 to 364 words across rounds with no round responsible, and a revision pushed the last
reference onto a twelfth page, which only the build revealed. Two consequences:

- The measurement is the closing action of a round, alongside the post-round regression in
  `revision-closure.md` §5. A round that changed prose without re-measuring is not closed.
- Where the limit is pages rather than words, the check is **on the built document**, not
  on a word count. Word budgets predict page counts badly once floats and references move.
  Build it and look at the last page.


At the venue check and in every audit, run the script on the draft against the budget file and
report:

```
| Section | Budget | Actual | Ratio | Finding |
```

Report sentence ceilings beside the word budgets, from
`python "<plugin>/scripts/sentence_metrics.py"` run on the draft
with the budget file:

```
| Section | Share over 40 words | Ceiling | Share over 60 | Finding |
```

A breached ceiling from the venue profile is MAJOR, reported with the long sentences
quoted, when the budget's `ceilings.splitter` equals the splitter the script ran with (the
script says so; a "not comparable" row is descriptive, never MAJOR, and means the profile
column or the draft was measured with another splitter version). Without a venue profile
there is no ceiling to breach, and no other venue's ceiling stands in
(`<plugin>/rules/venue-calibration.md`). The fix follows
`<plugin>/rules/writing.md` §2, "Qualifiers live with their evidence": relocate
qualifiers and design status to Methods, tables and Limitations, and split sentences as
`final-pass-checklist.md` item 6b describes. Never compress every sentence.

Severity: a section outside ±25% of budget is MAJOR (name where the words go or come
from); the whole paper over the kit's limit is CRITICAL. A prescribed section missing, or
an unprescribed section present at a venue with fixed headings, is graded here and nowhere
else (registry R-SECT; `venue-check.md` and `review-dimensions.md` point here), from the
venue's calibration set: CRITICAL where the venue's call makes the section a desk-reject
condition; MAJOR where the calibration set carries the section unanimously and the
template asks for it (at a data venue, venue profile §param `required_sections`; at any
other venue, the profile's Norms); the profile's own grade,
MINOR at most, where the published papers omit it; and no finding for an unprescribed
section where the template invites new sections. Without a profile the venue's fixed
headings are read literally and a missing one is MAJOR.

Length is
corrected by the deletion test and by moving content to its home on the placement map,
never by compressing every sentence; an under-length section is a signal that a move is
missing, not an invitation to pad.
