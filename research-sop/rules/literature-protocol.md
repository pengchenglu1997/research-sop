# Literature protocol: brief freeze, adversarial search, verification

Governs Phase 1 and every literature claim made later. It sits on top of the SOP's own Phase
1 rules (venue-community-first sweep, group-internal mapping, dataset origin paper read
verbatim, related-work matrix, term-provenance, PDF-in-hand, scoop check, exclusion policy,
citable-status tiers) and adds the parts the HKUST `deep-research` skill does well: a frozen
brief, deliberately adversarial search, and graded verification with no grey zone.

## 1. Freeze the research brief

Brief = topic + two or three answerable RQs + angle + intended reader + contribution type.
"Answerable" means each RQ names a construct with a data path (the RQ–data closure audit).
The brief is written into `RESEARCH_STATUS.md` with a date. Every later step answers to it;
a change is a logged amendment with a reason, not a drift. Title of the eventual paper =
topic + angle, never topic alone.

With no retrieval capability at all, a literature sweep is not run from memory; say so and
work from the researcher's `Reference/` folder only.

For venues the rule is `sop/cross-cutting.md` group 7 ("Venue facts are fetched, never
recalled"); every venue named in the brief has that fetch, its URL and date recorded in the
status file, before any fit or deadline judgment.

## 2. Search from adversarial perspectives, wide then narrow

Five perspectives, each with its own keyword set; a sweep from one perspective only is the
blind spot reviewers find:

| Perspective | Who would object, and what they would cite |
|---|---|
| Mainstream | the canonical studies of the phenomenon in the target venue's community |
| Critics | work arguing the effect is spurious, selection-driven, or an artifact of the data source |
| Adjacent fields | the fields that study the same phenomenon under another name (term-provenance check lives here). |
| Methodology | the measurement and identification literature for the design (event studies on cultural goods, record linkage, LLM-as-instrument calibration) |
| Application and policy | practitioners' and institutional reports (Pew, Circana, library associations), labeled as data sources, never as evidence |

Blind-spot check after the first pass: results all old → keywords missed the current wave;
results all from one group or one region → search the critics; no methodology hits →
the design has not been positioned; the nearest neighbor is in the researcher's own group
→ get the novelty split agreed in writing.

## 3. Related-work matrix, one row per anchor paper

Columns: question | data | method | finding | what it OFFERS our design | what it THREATENS |
reusable specifics | evidence level held (L1 PDF read / L2 abstract / L3 metadata) | citable
status (peer-reviewed / preprint / report) | **access tier and what it bought** | **can we
match it** | **closest design on our access**.

The last three are the access audit in `identification-and-access.md` §2, and they are not
optional for anchor papers. A paper whose identification rests on licensed or
platform-internal data is a paper whose design we cannot borrow, and discovering that at
drafting time has already cost the framing. A row at L2 or L3 licenses only "flagged, to be
assessed"; positioning claims require L1 and a one-line recipe comparison (their design /
data / estimand vs the project's).

A triage table (`deep-research` triage mode) is an L2 instrument by
construction: it decides what to read, and a paper's triage verdict never becomes a
matrix row, a card field or a positioning claim. A paper triaged "read" enters through
`reference-library.md` §2 and is read before it is described.

## 4. Verification, two steps, five grades, no grey zone

Step 1, existence and metadata: three query forms (full title; first author + keywords +
year; keywords only) against Crossref / Semantic Scholar / OpenAlex / Google Scholar / the
venue archive (the ACL Anthology for ACL-family venues), all reached through the web system (`<plugin>/rules/external-systems.md` X-WEB), and
`Reference/` first. Step 2, quote accuracy at the citation site: does the
prose claim more than the held level supports?

| Grade | Meaning | Route |
|---|---|---|
| VERIFIED | exists, metadata matches, quoted at a supported level | use |
| MINOR | metadata slip (year, venue) | correct from retrieval |
| MAJOR | the claim attributed to it is not in the text at the level quoted | rewrite down, or read the PDF and re-verify |
| UNVERIFIABLE | not found after three query forms with normal retrieval | does not enter the paper; never kept with a warning label |
| INCONCLUSIVE | tool error, timeout, rate limit | retry; if persistent, suspend to the researcher; never deleted on a hiccup |

A missing reference is better than a made-up one.

These Phase-1 grades are the coarse pass. The finer scheme used at drafting time
(is-academic-writer, citation verification: the grades) maps onto
them: MINOR becomes METADATA_MISMATCH; MAJOR becomes OVERCLAIM; UNVERIFIABLE becomes
NOT_FOUND; VERIFIED and INCONCLUSIVE keep their names; PREPRINT and PROVENANCE_DOUBT have no Phase-1 equivalent and
are decided there. On discovering an invented
citation: delete it, then re-examine every judgment that leaned on it. AI-sourced literature
claims obey the same rule as human ones: the verbatim quote from the retrieved text, or the
claim is not made; sub-agents return "COULD NOT OPEN" rather than infer from titles.

## 5. Absence claims need evidence too

"No study has examined X" is writable only after the five-perspective sweep and the
term-provenance search actually looked, and then as "to our knowledge, under these
searches". A gap claim without a documented sweep is a fabrication of a different kind.

## 6. Hand-offs

- Full survey needed: `deep-research` (its RQ-freeze and gates match this file; its output
  language follows the user's request; a survey that will be quoted is requested in English,
  default D-LANG of `<plugin>/rules/decision-rights.md` §4).
- A list of papers to sort before reading (a new preprint batch, a venue's proceedings, a
  report's bibliography): `deep-research` triage mode, then intake and cards for the
  papers it marks "read".
- Positioning paragraph and Related Work prose: invoke `is-academic-writer` (its Outline and
  Draft a section rows), which reads the matrix and enforces the hedge ladder.
