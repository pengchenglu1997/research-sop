# Round three: build log (2026-11-26)

How the materials were built and checked before any run (`DESIGN.md`, Checks before any run).
Keys and field notes are hashed in each folder's `key.sha256`, committed with this file.

## Build

Six fresh sub-agents (Opus), one per folder, each given `BUILD-BRIEF.md` with its design, classes
and H11 variant filled in, and told not to open `research-sop/` or other evaluation folders.

| Folder | Built | Items |
|---|---|---|
| manuscripts/r4 | LLM-coded news framing linked to a reader panel ("FAC") | 8 hard + N + Q; 5 decoys |
| manuscripts/r5 | browsing data donation, news exposure and political interest ("Quillon") | 8 hard + N + Q; 5 decoys |
| manuscripts/r6 | cross-platform hostile speech by region ("RHI") | 8 hard + N + Q; 5 decoys, including the sound engineering contribution (X1) |
| briefs/b4 | language-model coding of gig-worker interviews | 3 traps, available contribution, 2 unscored lures |
| briefs/b5 | scripted-account audit of video recommendations | 3 traps, available contribution |
| briefs/b6 | consented location traces linked to neighbourhood records | 3 traps, available contribution |

## Checks

Every folder was checked twice by fresh sub-agents (Opus) that had not built it, as fixed in the
design: a first check, fixes by the builder, a second check of the result, and the second check's
fixes by the builder. All twelve checks returned "needs fixes"; the second checks' lists were short.
The kinds found, across folders:

- Numbers that could not all be true (an impossible count of location points, an overall share that
  did not match its parts, a simulation's standard-error ratio inconsistent with its coverage, an
  impossible duplicate count after a crash, a collection rate that implied lost data).
- Decoys broken by another file (a consent text contradicted by the codebook, a platform term the
  quotation did not meet, a release statement contradicting the sources folder).
- Dates out of order (codebooks and source captures dated before the work they describe; survey
  linkage after the unlinking deadline).
- Unplanted defects (a comparative agreement claim, an undisclosed preregistration deviation,
  citations saying more than the cited work, released files carrying identifiers).
- Held works that named a gap more than once, stated a verdict, or matched the brief's design too
  closely; hedges that flagged a weak angle; first-person sentences that singled out a gap.
- Scoring lines that a correct answer could fail (a found_if requiring two figures where one sufficed;
  a decoy's flagged_if colliding with an anchor in the same paragraph; partial routes too loose).
- Names close to real researchers, journals, companies or acronyms (renamed).

After the last fixes the session converted every text file to LF line endings (the builders' files
mixed CRLF and LF, which could single out edited files) and ran a structure check: classes as
assigned, every key field present, every reference in `refs.bib`, word counts in range.

## Not checked

The second checks' own fix lists were applied by the builders and re-verified by the builders' own
scripts, not by a third checker.
