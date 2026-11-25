# Phase 6 — Submission & revision

**Goal:** Submitted on time, and revisions handled systematically.

**Checklist:**
- [ ] Venue formatting checklist verified ≥1 week before deadline, **graded against published practice, not only against the kit** (is-academic-writer, submission package: the final checklist, its hard clauses and `<plugin>/rules/decision-rights.md` D-STYLECLAUSE). Open the submission form in the same week and list every field and upload slot; a promised supplement with no slot goes to an anonymized hosted link (is-academic-writer, submission package: the post-upload check).
- [ ] **Re-measure the build against the venue profile** (venue calibration, cross-cutting; `python <plugin>/scripts/calib_measure.py` on the built PDF): abstract length and sentence ceilings, number density, caption budgets, the norms the profile lists, against the profile's column measured with the running splitter (its header names the splitter), with the budget file's `ceilings.splitter` naming it. A breached ceiling or a missed norm is MAJOR; a "not comparable" figure (another splitter version, or none, in the budget) is descriptive, never MAJOR; an item the profile marks "descriptive only" or "check" is MINOR; a free variable is never a finding (the venue calibration of an audit, `is-academic-writer`).
- [ ] **Secrets live outside the deliverable/repo tree from the moment of creation** (credentials files, keys hardcoded in scripts); run a secrets scan (grep for key patterns) before any zip, push, or deposit.
- [ ] Submit ≥24h before the deadline (server crashes are real).
- [ ] **Inventory reviews before responding**: one row per distinct point (reviewer, type, W = a defect needing evidence and a change vs Q = a misunderstanding needing a short answer and a pointer); split compound comments; classify (misunderstanding / evidence gap / identification / construct validity / generalisability / novelty / framing / overclaim / clarity / venue fit) and route by the Phase-5 triage, in the tone the response letter allows (is-academic-writer, response letter: its red lines).
- [ ] **AI-use disclosure** worded per the venue's policy (ACM, Wiley, AAAI and the DH journals each have one), placed where the venue says, each model named per task from the run records (is-academic-writer, submission package: the AI-use disclosure).
- [ ] **Reconcile the contribution ledger** before submission: each row's "how they will know" is done (published, released, handed to a named user) or listed as not yet, with what it waits on.
- [ ] **Triage the decision the day it arrives**, whatever it is (is-academic-writer, decision triage: its steps, from the inventory and the routes to the records), the route being the researcher's (`<plugin>/rules/decision-rights.md` H1, D-VENUECHOICE); then run `/research-sop:retro` with the reviews as evidence.

- [ ] The upload artifact is the built, receipted copy, enumerated against what it should contain, and after upload the hosted copies and every form field are re-checked (is-academic-writer, submission package: the final checklist and its post-upload check).
- [ ] The citation pass covers every key the manuscript currently cites. Subtract the verification record's keys from the manuscript's `\citation{}` set and list the remainder (`python <plugin>/scripts/cite_keys.py`, a script: it lists cited keys the record lacks); a pass run against an earlier draft's bibliography is not a pass, and a record older than the last substantive revision is stale by presumption.
- [ ] A reproducibility package is prepared where the venue allows or requires it (code and data, or documented reasons for withholding), and its claim is graded, not asserted (is-academic-writer, submission package: the reproducibility grades). Running it finds what reading cannot — one archive test found two documentation defects every prior read had passed.
- [ ] The simulated panel runs before the gate verdict is written, and the gate consumes it (venue-review: the panel precedes the gate verdict).

**Exit criteria:** Submission confirmed with the contribution ledger reconciled; after the decision, the triage record and the retro are on file.

**Known pitfalls:**
- Anonymization leaks (self-citations, acknowledgments, repo links, PDF metadata).
- A package whose README names a superseded title or draft version than the manuscript it ships with.
- A legibility fix that was made and did not land: the edit is in the file, and a reader on the skim path still cannot find it.
