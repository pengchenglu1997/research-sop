# Decision triage (the day a decision arrives)

Job: The steps and the record of the day a decision letter arrives: the decision, the inventory, the routes, the preprint check, the backtest, the records, the retro.

The letter comes in pasted, or from the email system (`<plugin>/rules/external-systems.md` X-MAIL) when it is connected and
the researcher names the message; that system is read only. Write the record to
`outputs/reviews/YYYY-MM-DD_<venue>_decision.md`.

1. **Name the decision** in the venue's own vocabulary (accept, minor or major revision,
   revise and resubmit, reject with reviews, desk reject, or a score that sets when the
   paper may return) and quote the line that says so.
2. **Inventory every point** (`<plugin>/shared/response-letter.md` §1), the meta-review and any desk-reject reason included.
   Sort each point four ways: fixable in the text; answered by evidence the project
   already holds; needs new evidence; scope or venue fit. A desk reject for scope is
   answered by the choice of venue or the framing, never by polishing prose.
3. **Lay out the routes**; the choice is the researcher's (`<plugin>/rules/decision-rights.md`
   H1, D-VENUECHOICE), and the rest of this triage runs without it: revise for this venue (its revise-and-resubmit
   round, or a later cycle where its rules allow), the next venue in project profile
   §venue_chain, the final form the researcher already decided (researcher profile §Closed
   decisions), or shelve. Each route names its venue's next submission date as fetched this
   session, with the URL; a date the fetched page does not show reads "no date posted",
   never a date taken from the letter or from memory, and no plan is built on a route
   without one. Each route also names its venue's submission preconditions
   (`<plugin>/shared/venue-requirements.md`, "Submission preconditions"). For a new venue, fetch its current call and read its profile; a
   venue without one gets the full calibration study before the paper is redrafted for it
   (`<plugin>/rules/venue-calibration.md`). A point that sank
   the paper at one venue may be routine at the next, or a desk-reject trigger there.
   At a review pool with commitment, the routes are the pool's own, from its profile's
   Fetched facts: resubmit a revision to a later cycle, or commit the reviewed paper to a
   venue that accepts the pool's reviews. Read there which routes exclude each other,
   which meta-review scores bar a resubmission for a cycle or for good, and how long the
   reviews stay valid for commitment; then read the committing venue's own call for its
   commitment deadline and restrictions. Its later decision (accept, accept to a
   secondary track such as Findings, or reject) is a second decision, triaged by this
   section when it arrives. The route sets where the project re-enters the SOP, and the
   status file's Current phase is set to match: a revision for this venue re-enters Phase
   5, and the draft-freeze gate, the internal review, the Phase 5 exit and Phase 6 run again
   on the revision; a new venue re-enters at its venue rows (Phase 0's profile and
   calibration, Phase 1's scope row, Phase 2's design floor), then Phases 5 and 6; the final
   form already decided, or no further submission, passes no further gate.
4. **Check the next target's preprint and anonymity rules**, fetched this cycle, before
   anything is posted. The rules of the venue that just decided no longer govern, and its
   statements and checklist facts are re-homed (`venue-statements.md` §1, "Statements
   and checklists do not travel").
5. **Backtest the panel** when a simulated panel ran on the submitted version: invoke
   `venue-review` backtest mode.
6. **Update the records, all in this step** (`<plugin>/rules/paper-state.md`):
   1. the paper's home: its `Status:` line, then the state below it;
   2. researcher profile §Own papers: the Status cell;
   3. project profile §papers and §venue_chain;
   4. the venue profile's History row: decision, date, and the two or three decisive
      points;
   5. the auto-memory pointer line, with the status word and date only;
   6. the decision log.
   7. when this record was written on another branch than the paper's, a copy of it on the
      paper's branch, so the home points to a file that is there.

   Then run `python <plugin>/scripts/check_status.py --project <project root> --memory <the
   session's auto-memory index>`. Fix every drift it reports. Each copy opens with the
   decision word and date. The home's uncommitted changes are listed for the researcher; commits are made when
   the researcher asks (`<plugin>/rules/decision-rights.md` D-COMMIT).
7. **Run `/research-sop:retro`** with the reviews as evidence for the skills as well as for
   the paper.

The record holds: the decision line; the inventory with its four-way sort; the route and
why; the preprint check with the policy line quoted; the backtest summary or "no panel
ran"; what was updated.
