# Venue reconnaissance (Part A)

Job: The inputs of a venue-fit retrieval and, per named venue, the current-cycle scope, exclusions, timeline, format authority, policies and recent output.

## 1. Inputs

- The idea, in the user's words (one paragraph is enough).
- Target venue(s) the user names; if none, the project profile's venue chain, else the two
  or three most plausible from the paradigm, marked inferred; the choice stays the user's
  (`<plugin>/rules/decision-rights.md` H1, D-VENUECHOICE).
- Optional: contribution type (empirical / method / dataset / theory / system), the data
  in hand, the intended reader, any deadline.

## 2. Part A: venue reconnaissance

For each named venue, retrieve and record with the URL:

| Item | Where to find it | Why it matters |
|---|---|---|
| Scope statement and track list, **for the current cycle** (check the year on the page; a last-year CFP is not evidence) | CFP / "Aims and scope" page | contribution type must appear |
| Exclusion or desk-reject policy | CFP, author guidelines, editor's notes | a venue can rule out a whole contribution type |
| Review model and timeline | CFP: deadline, notification, R&R rounds, cycles per year, each date handled as `<plugin>/rules/sop/cross-cutting.md` group 7 says (computed against the session date, never asserted) | notification-date arithmetic when a career event depends on it |
| Format and length | the **format authority** the CFP points to, fetched with it (`<plugin>/shared/venue-requirements.md`, "Format authority", with its seed table) | scope of the paper that fits; what counts toward the budget; figure and reference rules |
| AI-use and data-availability policies | author guidelines / ethics page | affects what must be disclosed and released |
| Recent output | last 2–3 years of proceedings or issues (venue site, OpenAlex venue filter, DBLP for CS) | what this community actually publishes |

From the recent output, pull 5–10 papers on the idea's topic or with the same
contribution type. For each: title, authors, year, one-line topic, method family, data
type, and the URL or DOI. This set is the "venue-community norm". When only titles are
retrievable (the venue site is walled and the APIs return no abstracts), say "titles only;
confirm" and grade the method-family and data-type criteria in Part D no higher than
Yellow. "Review model and timeline" is N/A, not Yellow, for a rolling-submission journal
when the user has no deadline; say N/A.
