# Slate design: charges, size, composition and model assignment

Job: How the slate is written before spawning, its size and composition by venue type, the worker class of each reviewer, and what the slate line always states.

## 1. Slate and charges

Design per `expertise-profiles.md` and `stances-and-charges.md`: one profile each covering the exposure surface, a
spread of stances with at least one skeptic, two or three charges per reviewer drawn from
the load-bearing claims, and a worker class per reviewer (`own-work`). Write the slate line (§3) into the record before spawning, so
the design is visible even if a reviewer returns something odd.

## 2. Slate size and composition by venue type

| Venue type | Slate | Notes |
|---|---|---|
| Conference with AC (ICWSM, CHI, CSCW, FAccT) | 3 reviewers plus AC meta-review | AC writes a recommendation, not a fourth review |
| Journal (JASIST, JCA, Poetics, MISQ) | 2 reviewers plus a handling editor | the editor's letter outranks the reviewers and says which changes are required and which suggested |
| Data venue (Post45 DC, JOHD, JCA data sets) | 1 data-paper reviewer plus 1 domain reader plus editor | validation and reuse dominate; findings are optional |
| Peer-review pool committing to several venues (ARR for the ACL family) | 3 reviewers plus an area chair's meta-review | the form's own scores and outcomes come from `venue-forms.md`; for a method paper the ML / NLP methods reviewer takes the methods seat beside the loaded reviewer and the domain reviewer, and carries the reproducibility charge; a separate reproducibility reviewer is the fourth reviewer the rule below allows, only when the claim rests on a released artifact |
| Workshop or short paper | 2 reviewers, no AC | shorter reviews, blunter decisions |

Add a fourth reviewer only when the paper genuinely spans four expertise areas; a slate
larger than the venue's actual practice inflates the apparent consensus. A method paper
(`<plugin>/shared/review-severity-and-paradigm.md` §2) at any venue
puts the ML / NLP methods reviewer in the methods seat. A qualitative paper puts the
qualitative-methods reviewer there, and a design or artifact paper the HCI and design
reviewer; a paper that is both (a formative study and an artifact) gives the seat to the
reviewer of its main contribution and adds the other's charge to that reviewer.

## 3. Model assignment and the slate line

The reviewers are `own-work`-class jobs, run headless (`reviewer-run-modes.md`); the AC
meta-review and the bar table are in-session checks, because they read the session's
evidence; measuring, set assembly and the packet are scripts (`<plugin>/rules/workers.md`). The slate line, the record that
file's rule 7 names, opens with the run
mode (`reviewer-run-modes.md`: `headless`, or `in-session reviewers, memory inherited`),
before the reviewers, and names the class of each reviewer. **It always states the run
mode and that every reviewer is the same model family**: a single-family panel accumulates shared blind spots across
runs, and a reader who is not told cannot discount the agreement between its reviewers, so
a reader of the record knows how far the readings can be told apart. Disclosure is not
conditional on there being something good to disclose.
