# AC intake and the reviewer packet

Job: What the area chair settles before the slate, and building the anonymized reviewer packet, PDF and length traps included.

## 1. AC intake

Read the manuscript once as area chair and settle, in the AC's private notes:

- Paper type and paradigm, judged by method.
- The three to five claims the decision will turn on.
- The expertise the paper touches, which determines the slate.
- The venue's likely reader.
- When an earlier panel judged a previous version: the length and sentence-metrics delta
  against that version (body and abstract words, share of sentences over 40 words;
  `python <plugin>/scripts/sentence_metrics.py` on both), copied
  into the record's header. A body that grew with no new finding is named in the
  meta-review, and the triage table gives each proposed action its word cost.

Read the AC's context sources (SKILL.md, "Context sources"), the venue profile among them; at an
uncalibrated venue `<plugin>/rules/venue-calibration.md` applies (`<plugin>/rules/decision-rights.md`
D-UNCALIBRATED). Fetch the form and guidelines
(`venue-forms.md` §1). Build the calibration set and the venue bar table
(`<plugin>/shared/calibration-set.md`), starting with same-venue papers already in `Reference/`. Derive or
reuse `outputs/section_budget_<venue>.json` so the length axis is measured rather than
felt.

## 2. The reviewer packet

Reviewers must not see the author, the project, or the intent. Build the packet with:

```
python <plugin>/scripts/prepare_packet.py <manuscript> \
    --authors "<author 1>,<author 2>" --org "<affiliation 1>;<affiliation 2>" \
    --out outputs/reviews/packet
```

Take every author's name and affiliation from researcher profile §Identity (the
researcher), project profile §collaborators (everyone else) and, when present, the private
companion `<home>/private/researcher-private.md` §Identity (mentors,
advisor, collaborators; read only, a source of names for `--authors` and nothing else);
names are separated by commas, affiliations by semicolons. A fact no file holds follows
`<plugin>/rules/decision-rights.md` §3: a missing name or affiliation takes D-COLLAB.

It strips the title block, author and affiliation lines, acknowledgments and funding,
self-identifying repository URLs, and any "in our previous work" phrasing, writes
`packet.md` plus `redactions.md` listing what it removed, and reports anything it could
not resolve. Read `redactions.md` before sending: a leak the script missed (a dataset
named after the lab, a distinctive prior-work sentence) breaks the simulation quietly.

The packet is passed to reviewers inline (a headless reviewer, `reviewer-run-modes.md`, has no file access) or,
in-session, from the packet directory. Never pass anything SKILL.md hard rule 1 keeps
out (for the library, `<plugin>/rules/reference-library.md` §6d, which the builder enforces): a reviewer that can browse the repository will read the audit records.

**When the input is a PDF.** Pass `--already-anonymous` if the file is the anonymised
submission itself: that file *is* the packet, and the builder validates and passes it
through rather than redacting it again. The specific trap is the Acknowledgements section,
which at some venues carries required disclosures such as AI use (check the fetched
CFP and venue profile §param disclosure_location); stripping it changes what the reviewer
is asked to judge, and a reviewer who cannot see the disclosure cannot grade it.
Two-column extraction interleaves columns, and the builder says so when it detects
short-line structure; read `packet.md` before sending, or build from the source `.tex` or
`.docx` instead.

**Length measurement on a PDF is not a word count.** `section_lengths.py` warns when less
than 85% of the document falls under a recognised heading, which is the normal outcome on a
PDF text layer. When it warns, do not report its section figures; measure against the
fetched kit's limit and what it counts (venue profile §param page_limit_basis). For a page
limit, take the page position of the last counted block, counting the references only if
the kit counts them (the profile's value says); for a word limit, count words
(as the kit says what counts).
