# The Discussion screen

Job: The measured screen of the Discussion's status terms, negations and calibrated verbs, read against the venue profile.

In the Discussion, count three things with these exact lexicons: status terms as a raw count, and the other
two per 100 words. `python "<plugin>/scripts/disc_screen.py" <manuscript>`
counts them.

- design-status terms: registered, preregistered, confirmatory, exploratory, post hoc,
  frozen, SESOI, threshold, estimated, pre-specified, follow-up run;
- negation and limit markers: not, no, only, cannot, rather than, although, though,
  without, neither, nor;
- calibrated verbs: may, might, could, likely, possibly, perhaps, suggest, appear, seem,
  arguably, potentially, tend to.

Read the Discussion sentence by sentence when it crosses the venue's screen
(venue profile §param discussion_screen; in the budget file the object
`"discussion_screen": {"status_max": n, "neg_per100_max": n, "hedge_per100_min": n}`,
placed as `<plugin>/shared/budget-file.md` says). The screen fires on more status terms than
`status_max`, or on a negation-marker rate above `neg_per100_max` together with a
calibrated-verb rate below `hedge_per100_min`, all three read from the profile. That
combination means scope is being carried by negated clauses rather than by a calibrated
verb. At a venue without a profile, or whose profile reads "not measured" for this key,
there is no screen: `disc_screen.py` runs without
`--budget`, its counts are reported as the draft's own values without comparison, and no
other venue's thresholds are shown or used to pick passages
(`<plugin>/rules/venue-calibration.md`). The screen only
locates where to look; a
preregistered or pre-specified (internal freeze) design may keep a status term where it
bounds a claim. The thresholds are provisional. Negation also rises with every bounded null
stated plainly, which is correct practice, so a flagged null is read, not cut. The
calibration ranges behind each threshold (status terms, negation and calibrated-verb
rates across the accepted Discussions) are in the profile's `discussion_screen` row.
