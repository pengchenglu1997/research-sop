# Figure audit

Job: The tagged audit of the exhibits on a rendered page.

**Build the page and look at it. This is a precondition of the audit, not advice.** A
figure is not what the plotting script says it is. Judging from source, from a word count,
or from the caption alone lets a useful figure be deleted as redundant, a panel label sit in the wrong
place, and text overflow its box through many versions, because no one rendered the page. None of these is visible in the
script.

So: compile or export the page the figure will appear on, at the venue's column width, and
open it. Until that has happened the audit has not started, and any finding about layout,
overflow, legibility or whether the figure earns its place is unsupported. If the page
cannot be built (no toolchain, missing data), say the audit is blocked and what is
missing; do not substitute a reading of the source.

The tagged items below assume a rendered page exists. Where the reviewer has only the
script, every `[inspection]` item about appearance drops to `[user-verify]`, and the audit
says so.

Tagged like the review gate: [inspection] when the image or code is
available to read, [user-verify] when only the description is.

**Free variables are never findings.** An item the venue profile lists under Free
variables (for example Figure 1's page, topic vs finding captions, or an exhibit count
above the profile's floor) is reported as craft advice, never as a finding (`review-dimensions.md`, "Venue
calibration").

- [inspection] every exhibit appears in the exhibit ledger with exactly one claim, and that
  claim is stated in the prose (`exhibit-design.md` §2); no orphans, no contribution without an exhibit.
- [inspection] the figure walk narrates the argument in exhibit order (`exhibit-design.md` §3).
- [inspection] caption's first sentence is a finding.
- [inspection] caption within the venue's caption budget, figure and table,
  keys excepted (venue profile §param caption_words_max). Report each caption's word count; flag any that is longer, and name
  what should move to the Results text, a table note or the appendix. With no profile, the
  counts are reported on their own (`<plugin>/rules/venue-calibration.md`).
- [inspection] every quantity named in the caption appears in the results
  log at the same value.
- [inspection] axis labels carry units; N and window stated.
- [inspection, rendered page required] nothing overflows its box or the column: axis
  labels, panel labels, legends, long tick labels, and caption text all sit inside their
  bounds at final size.
- [inspection, rendered page required] panel labels sit on the panels they name, and the
  order matches the order the prose walks them in.
- [user-verify] vector export, font size checked at final column width, colour-blind and
  greyscale check, no exhibit shrunk to fit.
- [user-verify] exhibit page budget respected; single-column unless the content needs full
  width; Figure 1 on page one or two for a conference paper (`exhibit-design.md` §4).
- [user-verify] the figure was regenerated from the frozen data version
  after the last instrument change.
