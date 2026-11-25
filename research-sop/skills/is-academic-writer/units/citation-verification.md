# Citation verification ladder

Job: Whether the citations in delivered prose are real, correctly attributed and quoted at a level the evidence supports, checked by a separate verifier sub-agent (an in-session check).

This unit checks three things about each citation: the work exists, it is attributed correctly, and the sentence says no more than the evidence held can support. It does not replace the rules that prevent other fabrication while writing. It does not replace the rule that close claims need the PDF in hand. Apply all three.

## 1. Why the check needs a separate verifier

A writer who recalled a wrong citation will tend to recall it again on review. The same memory that produced a plausible author and year for a Twitter polarization study will also confirm them. Checking in the same context therefore fails, however careful the reread. References have an advantage over most claims: they can be looked up. So give the check to a separate verifier. It must have search, and it must not see the reasoning behind the draft.

The SOP already records two failures of the same-context kind: a theory
lineage asserted from *filenames*, and a paper attributed to the wrong
authors from a DOI. The verifier's job is to make those impossible to
deliver.

## 2. The capability ladder

The standard is the same on every rung. Only the available means differ. Use the highest rung the session allows, and disclose any weaker means in the delivery note.

- **Rung 1, a separate verifier sub-agent (preferred).** An in-session check (`<plugin>/rules/workers.md` §2). It lacks the drafting reasoning but inherits the project's `CLAUDE.md` and memory; the delivery note says so. Give it only the cited prose, reference list and path of `Reference/`.
  It checks each entry against the local PDFs first (an L1 source
  the writer may simply have mis-cited), then against retrieval (Crossref,
  Semantic Scholar, Google Scholar, OpenAlex, the venue's own archive; for
  ACL-family venues and Findings, the ACL Anthology).
  This verifier is an `extract`-class worker (`<plugin>/rules/workers.md`),
  because existence and metadata matching is mechanical: a script checks what can be
  checked (quotes with `<plugin>/scripts/verify_quotes.py`, keys with
  `<plugin>/scripts/cite_keys.py`) and the writer reads the rows the script flags
  (`<plugin>/rules/workers.md` rule 1 and the `extract` class; worker completion is still
  not acceptance). This
  worker's value is that it says NOT_FOUND, INCONCLUSIVE,
  or COULD NOT OPEN honestly rather than producing a plausible line. Two
  things go elsewhere: an OVERCLAIM judgment on one of the manuscript's sentences is
  an in-session check on the `judge` model, and any entry the verifier marks ambiguous instead of
  resolving goes to a `judge`-class worker.
- **Rung 2, same-context grounding.** Use this when no sub-agent is available but search works.
  Set the drafted entry aside and rebuild each reference from what search returned.
  Do not fill gaps from recall. Say in the delivery note that this check is weaker
  than a separate verifier.
- **Rung 3, closed book.** Use this when there is no search. Cite only references the user
  gave or PDFs in `Reference/`, and make claims at citation level only.
  The delivery note says that nothing was separately verified.

Literature found by general web search and not in an index is L3 at most. This covers many Chinese-venue papers and grey sources, such as platform transparency reports.

## 2b. A pass has a date, and goes stale

A verification record is a claim about a *bibliography at a moment*, not about the paper.
Revision adds and swaps citations, so a pass run against an earlier draft's bibliography is
not a pass on the current one, however thorough it was. In one review a record six weeks and
roughly thirty versions old still read as current, and seventeen of the manuscript's
thirty-four live keys had never been covered by it.

The check is mechanical and takes a minute; `python "<plugin>/scripts/cite_keys.py"` does
the key diff (a script: it lists cited keys the record lacks and record keys no longer cited):

1. Extract the keys the manuscript actually cites now (`\citation{}` entries from the `.aux`,
   or `\cite*{}` from the `.tex`, or the reference list for a Word or Markdown draft).
2. Subtract the keys the verification record covers.
3. The remainder is unverified. List it; do not average it into a pass rate.

A record older than the last substantive revision is **stale by presumption** and is
re-run for the remainder, not trusted for it. Record the pass date and the key count it
covered in the record itself, so the next reader can do the subtraction without rerunning
anything.

## 3. When the separate pass is mandatory

| Situation | Separate pass |
|---|---|
| Full paper, several sections or Final mode | Mandatory, whatever the citation count |
| Any other text, three or more citations in total | Mandatory |
| A paragraph or short section, at most two citations | Deferred; they count toward three, and the pass runs when three is reached |
| No citations | Not triggered |

Three is a working cutoff: one or two references are quick to look up by hand.

## 4. What the verifier does per citation

**Step 1: existence and metadata.** Look in `Reference/` first. A matching local PDF is VERIFIED at L1. Otherwise search with three query forms:

1. the whole title;
2. the lead author with key terms and year;
3. key terms only, such as "crowd annotation disagreement hate speech".

Compare the bibliographic fields one by one: authors, title, year, venue, volume, pages and DOI where given.

Keep a failed search apart from a search that found nothing. An error, a timeout, a rate limit or a run where everything comes back empty is INCONCLUSIVE, not NOT_FOUND. NOT_FOUND needs three working searches with no hit. This way a broken tool never removes a genuine work. If one query form fails, run it again before grading the entry.

**Step 2: quote strength, where the work is cited.** Read each sentence that carries the citation. Saying that a paper addresses a topic, such as survey nonresponse, needs metadata only. Reporting a result, a procedure or an omission needs the text. "They did not weight the panel" is an omission claim. Without the PDF in `Reference/` or text supplied by the user, grade such a sentence OVERCLAIM. This step enforces the PDF-in-hand rule.

**Step 3: verbatim evidence.** For every claim above citation level that the
verifier confirms, it returns the supporting sentence quoted verbatim with
page or section. "Read" means the extracted text was actually retrieved,
not that the file exists (SOP cross-cutting rule). If it cannot open the
file, it says COULD NOT OPEN; it never infers from titles or snippets.

## 5. Status grades and resolution routes

| Status | Meaning | Resolution |
|---|---|---|
| **VERIFIED** | The work exists, its details match, and the claim stays within the evidence held | Keep |
| **METADATA_MISMATCH** | The work exists, but one or more details differ | Correct from search; if the search result itself is implausible or contradicted, the user decides |
| **NOT_FOUND** | Three working searches returned no hit | Remove the citation and any sentence depending on it, or find a real source |
| **OVERCLAIM** | The sentence says more than the evidence held can support | Lower the claim, or have the user read the PDF |
| **INCONCLUSIVE** | Search failed, so existence is unknown | Retry; never pass or delete; if it still fails, hand it to the user |
| **PREPRINT** | found, but not peer-reviewed | allowed for positioning only ("concurrent work exists; we differ by..."), never as support for a factual claim (SOP citable-status tiers) |
| **PROVENANCE_DOUBT** | the work exists but its own reliability is in question: an unreviewed preprint from a venue-less source, a paper whose numbers no one has replicated, or a recent text whose provenance cannot be established | usable only with the doubt stated in the sentence that cites it, or dropped. Load-bearing claims do not rest here |

In Final mode, no status is settled by putting a bracketed tag in the prose. Resolve the entry or hand it to the user outside the text. In Draft mode, an open entry may stand as `[CITE]` or `[UNREAD]`, provided its status is recorded with it.

## 5b. Provenance era

Two checks that matter more each year, both cheap:

- **Is the cited text itself reliable?** A source that is unreviewed, unreplicated, or of
  uncertain authorship gets `PROVENANCE_DOUBT`, and a load-bearing claim is never left
  resting on it. This is not about when a text was written; it is about whether anyone
  competent has checked it.
- **Is the number we are repeating a primary number?** A statistic that circulates through
  secondary sources acquires authority without acquiring support. Trace it to the study
  that produced it or drop it; the SOP's own pitfall list records that widely repeated
  figures are sometimes fabricated. This applies with full force to figures encountered in
  summaries, overviews, and generated text of any kind, including this assistant's own
  earlier output in the same project.

## 6. Sub-agent prompt template

```
You are verifying citations in a paper draft. You receive only the prose and
the reference list; you do not know how they were written and must not
assume good faith.

Inputs: <prose with citation marks>; <reference list>; Reference/ folder at
<path>.

For each reference: (1) check Reference/ for a matching PDF and, if present,
open it and extract text; (2) otherwise search with three query forms (full
title; first author + keywords + year; keywords only) using <available
tools>; (3) at each citation site, decide whether the prose makes a
citation-level or a full-text-level claim; (4) for full-text-level claims,
quote the supporting sentence verbatim with page/section, or grade OVERCLAIM.

Return one row per reference: ID | status (VERIFIED / METADATA_MISMATCH /
NOT_FOUND / OVERCLAIM / INCONCLUSIVE / PREPRINT / PROVENANCE_DOUBT) | evidence
(verbatim quote or retrieval metadata) | proposed fix. Say COULD NOT OPEN or
COULD NOT SEARCH explicitly; never infer from a title or a snippet. Download nothing to a
scratch directory; if you fetch a PDF, save it into Reference/ following the
folder's naming convention and say so.
```

## 7. Honest boundary and convergence rule

The pass finds invented works, wrong details and claims that go beyond metadata. It cannot find a genuine paper that is itself wrong. If a published study miscoded its Reddit sample, its reference still passes here. Only the user's close read can catch that. Corrections also still rest on model judgment and fallible search, so do not present them as certain.

Hold delivery until every problem entry is settled. Settled means verified, corrected, removed, lowered, or handed to the user. Return open entries to the writer with their status and the reason. The writer revises the affected sentences only and leaves the rest of the prose alone. Then check those entries again.
