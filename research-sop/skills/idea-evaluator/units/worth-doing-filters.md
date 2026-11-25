# Worth doing: six filters

Job: The worth-doing filters W1-W6 graded per candidate against the venue profile, the deciding filters first, and the topic-side items that are not filters.

**Venue profiles.** The filters read the target venue's calibration profile
(`<home>/venues/<venue>.md`; research SOP,
"Venue calibration, every paper"). These filters and the doable ones carry no venue's counts: each filter names
the profile row or section it reads (mostly the profile's Topic and design bar, Free
variables and Fetched facts), and the count stands there. An `Example (<venue> profile,
<year>)` line shows one venue's value for scale and grades nothing elsewhere. If no
profile exists, either run the topic-and-design pass of the
calibration study first (invoke `venue-review` calibrate mode), or, while
candidates are still being compared, treat the venue as "uncalibrated" (`<plugin>/rules/venue-calibration.md`):
the venue filters are graded "unverified", no other venue's figures stand in, and the
brief does not freeze until that pass has run.

The venue profile names the filters that decide most cases at that
venue (venue profile §param deciding_filters). Grade those first, each
with the definition the same profile gives (§param data_role_grades and
its Topic and design bar; a data-role filter first asks whether the data
are of the kind the venue's scope clause names at all). A candidate that
meets a scope exclusion of the current call carries a desk-reject risk
whatever its other grades (W4 below).

Grade each candidate pass, fix or fail on each filter. A fail that recutting cannot fix
ends the candidate.

- **W1, spine.** It sits on the research spine (`distill-path.md`), or it is labelled a side project
  with a reason. With no spine recorded, W1 is "n/a (no spine recorded)" and is not
  graded.
- **W2, a stake with bearers and a belief. Graded first, before the venue's deciding
  filters.** Read the card's stake row against the stake test
  (`<plugin>/rules/idea-audit.md` §0): a candidate that fails it is recut from the
  consequence or failed, and is not graded further. Then name the belief the headline would
  correct and who acts on it (the card's "belief it tests"). A candidate whose
  headline corrects no belief anyone acts on, corrects only a belief the closest work's
  field already rejects (`<plugin>/rules/novelty-audit.md` T2), or has no
  reach beyond its own case (the card's "reach") is a measurement project: recut it, or
  fail it.
  - Read the stake row of the venue profile's Topic and design bar: how often its papers
    name an affected party, and, counted separately, how often they index the stake to a
    group of people rather than an institution.
  - Where that second count is a check (at threshold, or reached only with a borderline
    paper) and the bearer is only an institution or a field, note it as a venue-fit risk.
- **W3, the gap the venue's papers argue.**
  - **Gap type.** Read it from the venue profile's Topic and design bar. Where the
    venue's papers all argue an empirical gap about a named phenomenon or setting and none
    rests on an algorithm, a methods aim passes only when demonstrated on such a setting
    (the profile names its instance). Where the profile records no restriction, the SOP's
    three gap types (empirical, theoretical, methodological) are all open, as the venue's
    papers show. An empirical gap of a new setting, data or category counts only when the
    closest work's result would not predict the headline there (`<plugin>/rules/idea-audit.md` F1, the
    predictability test); the venue's gap type does not override that test.
  - **Non-trivial.** The nearest work, including the researcher's own, could not close the
    gap with one more arm, wording, model or variable (SOP Phase 0 substantiveness).
  - **Provisional at distillation.** The grade rests on the card's closest works, found at
    metadata level (`<plugin>/shared/closest-work.md`; the level is `<plugin>/shared/retrieval-tools.md` §2). The documented
    sweep belongs to Phase 1, after the brief is frozen.
  - **Without retrieval,** W3 carries the label of `<plugin>/shared/retrieval-tools.md` §1, and no candidate
    is frozen on it.
- **W4, venue scope and data role (per the venue profile).** Read the venue's scope clause
  and its data-role grades from the profile (venue profile §param data_role_grades, and its
  "Topic and design bar" section). A profile that records no data-role requirement leaves
  W4 to the scope clause and the exclusions. At an uncalibrated venue W4 is "unverified".
  Two questions, in order.
  1. **Only where the profile has a web or social-media scope clause: are these web or
     social-media data at all?** Platform- or user-generated traces, or web-published
     records of online behaviour, count. Administrative records, sales lists and catalogue
     metadata do not, and neither do human-subject responses. At such a venue, a "No" is
     Red, whatever role the data play.
  2. **What role do they play?** Grade it with the profile's single data-role definition
     (venue profile §param data_role_grades, which points to the definition under its
     Topic and design bar); the grades and their fixes are read there, never copied here.
     A Red candidate is routed to a venue whose scope fits (`fit-analysis.md`) or dropped.

  The venue's exclusion text is read raw or by hand; a summarizer fetch is not a fetched
  policy. The profile's Fetched facts quote each exclusion clause and mark any that is
  unconfirmed. Where a clause excludes LLM papers without evaluation on the venue's own
  kind of data, a Red LLM candidate carries a high desk-reject risk.

  Enter the grade in the fit matrix (`fit-analysis.md` §2) under "scope exclusions", which feeds F2.

- **W5, one case, one headline.** Two or more findings of equal weight mean a split. Read
  the case row of the venue profile's Topic and design bar: where its papers study one
  case (one platform or pair, one domain, one window), the framing may be broad while the
  evidence stays narrow.
- **W6, a reason for the case.** Where the profile's Topic and design bar records a
  reason for the case, write it in the venue's form, usually the case's prominence plus a
  property the design needs (the profile quotes instances). If no such sentence can be
  written, the case was chosen for convenience. Say so, or choose again.

**Not filters.** The topic-side items the venue profile lists under Free variables or
Not required (for example a dated why-now, implications addressed to named actors, a
named theory, manipulation versus observation, a human-subject arm, a numeric reach
figure, new versus reused data) are free variables; a candidate is neither stronger nor
weaker for them. "A named theory" there is a label in the framing; what the finding
changes in a social-science question or theory is not a free variable: it is the reach
(the card's row; spine field 11).
