# Figure and table rules

Job: Venue specifications from the author kit, the universal figure rules with the caption budget, captions, table conventions and tool guidance.

## Venue specifications come from the author kit

The figure specifications are set by the venue's format authority, fetched before a
figure audit and cited (`<plugin>/shared/venue-requirements.md`, "Format authority"); the universal rules
below are the floor, the kit is the spec.

The typographic clauses in particular are unevenly enforced, so check what the venue's
recent papers actually do before calling something a violation: a minimum in-figure type
size that published papers at the same venue routinely go under is a recommendation, not a
gate. Grade it as the submission package does, and keep the legibility argument separate
from the compliance one — a figure whose type is unreadable at column width is a real
problem for the reviewer whether or not the kit is enforced, and that is the argument to
make.

## Universal rules (every figure, every venue)

- Vector export (PDF, SVG, EPS); raster only for photographs or maps with
  raster base layers, at 300 dpi or more.
- Fonts at least 8 pt after scaling to column width; design on a small
  canvas rather than shrinking a large one.
- Colour-blind-safe palette; never colour-only encoding (add shape, line
  style, or direct labels).
- Alt text for every figure where the venue or its publisher asks for it
  (the author kit or the venue profile's Fetched facts): what the figure
  shows and the finding it carries, in one to three sentences, not the
  caption repeated.
- Self-contained caption whose first sentence states the finding ("Fig. 2: Official pages
  dominate the assistant's answers across all prompt framings": a reader skimming only
  exhibits gets the whole argument); then
  what is plotted, unit of observation, N, window, and any exclusion. These can be met
  by pointing to where they are stated; they need not all be listed in the caption.
- **Caption length budget (venue-tunable).** A main-text figure caption has three parts:
  1. a finding sentence;
  2. one sentence of reading convention: units, uncertainty, what shading or lines mean,
     and whether panels share an axis;
  3. at most one short label per panel.

  The target is the venue's figure-caption budget (venue profile §param
  caption_words_max). With no profile there is no target:
  report the count (`<plugin>/rules/venue-calibration.md`).
  - Set descriptions, contrast definitions, exclusions and secondary numbers go
    elsewhere: to the Results text (only where they are already stated there), a table
    note or the appendix. They never go into a paragraph-length caption.
  - Reading conventions and labels that limit a panel (a subset note, a shading key) stay.
  - A table caption may define columns and must keep any symbol or letter key needed to
    read the table. Otherwise it keeps to the table budget (venue profile §param
    caption_words_max, its table value), with provenance moved to the appendix.
  - The calibration counts behind both budgets (how many captions sit at or under them,
    the median, any exception) are in the profile's `caption_words_max` row.
- Honest axes: zero-based for counts and shares unless the caption says
  otherwise; log scales labelled as such; no truncated axes that manufacture
  a slope.
- No 3D, no chartjunk, no default-library styling in a final draft.
- Names in the figure match names in the prose and section titles exactly
  (if the figure says "treatment window", the text does not say "exposure
  period").
- Every table caption states N, window, and unit, or points to where they are stated; notes define every
  abbreviation and star convention once.

## Table conventions

- One table, one comparison. A table that needs a paragraph to explain
  which column to read is two tables.
- Effect size with uncertainty, then significance; exact p unless below
  .001; every percentage travels with its base N.
- Robustness tables go to the appendix with a one-sentence summary in the
  text giving the range across specifications.
- Data-paper tables: per identifier column, coverage, provenance, license,
  and a validation number.

## Tool guidance

| Exhibit | Primary | Alternative | Why |
|---|---|---|---|
| Results plots | matplotlib/seaborn or plotnine from a script in the repo | R ggplot2 | reproducible from the frozen data; regenerated at submission |
| Pipeline or design diagrams | draw.io | PowerPoint | editable, aligned, exports vector |
| Conceptual figure (Figure 1) | draw.io or PowerPoint | Figma | mixed text, icons, arrows |
| Maps | geopandas or QGIS | Datawrapper | projection stated in caption |

Every results figure regenerates from a script committed with the data
version it used (SOP Phase 4 exit criterion); the script path goes in the
figure's working note, not in the caption.
