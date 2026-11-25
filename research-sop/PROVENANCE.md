# Provenance of borrowed material

Much of this plugin is the user's own, but text and mechanisms in it come from sources
the user supplied. Recorded here so the lineage is visible if the skills are ever shared,
and so a later reader can go back to a source rather than re-deriving it. A comparison
on 2026-11-24 with every version of the first source below (runs of eight or more identical words)
found about 15,300 shared words. The passages were removed the same day; replacements were written by
model sessions given functional notes prepared by a reader of the old text, without the text itself.
Short phrases may remain; the check does not detect translation or paraphrase. The other public
sources were compared the same day and share common phrases only
(`THIRD_PARTY_NOTICES.md`). Elsewhere the mechanism was adapted to IS, information
science and digital-humanities work, and the parent skills' own rules win on conflict.

What each source's licence requires is in `THIRD_PARTY_NOTICES.md`. The HKUST paper-skill family (first
row) is `github.com/HKUSTDial/Supervisor-Skills`; none of its modules is shipped here (`vendor/README.md`).
The other GitHub repositories below each carry
their own licence file. Material adapted from eight further sources (two private documents and six repositories) was removed on 2026-11-24 with the passages recorded as holding it; traces of ideas may remain.

| Source | Date consulted | What was adapted | Where it lives now |
|---|---|---|---|
| HKUST paper-skill family: `idea-evaluator`, `deep-research`, `tech-paper-template`, `intro-drafter`, `paper-writer`, `paper-polish`, `pre-submission-reviewer`, `rebuttal-guidance`, `figure-designer`, `benchmark-paper-template`, `vibe-research-workflow`, `drawio-reconstruction` (read locally; the last one is not used here) | 2026-09-08 | evidence hierarchy L0–L4, citation verification ladder, prose-delivery prohibitions, meaning-preservation test, AI-tone guardrails, severity taxonomy, enforceability-tagged integrity gates, reviewer-mindset library, fatal-flaws audit, thinking template and consistency checks, pipeline stage table | `is-academic-writer/units/*`, `research-sop/rules/*`, `research-sop/shared/*`; no module is shipped (`<plugin>/vendor/README.md`) |
| `lensback940701/manuscript-revision-closure` | 2026-09-11 | four closure verdicts; evidence-side and submission-side hold codes; closure separated from submission readiness; material root cause as the reopening criterion | `is-academic-writer/units/revision-closure.md` |
| `imbad0202/academic-research-skills` | 2026-09-11 | R&R traceability verification of claimed changes; reviewer concession threshold; source-provenance doubt as a citation grade; documented gate overrides | `review-argument-ledgers.md`, `venue-review/units/rebuttal-sim.md`, `citation-verification.md`, `research-sop` gate skill |
| `brycewang-stanford/Auto-Empirical-Research-Skills` | 2026-09-11 | confirmation of the identification-strategy checklist and replication-package practice. **Deliberately not adopted**: its AI-detection evasion and watermark-removal material, which conflicts with venue AI-disclosure compliance; the boundary is stated in `prose-bans.md` | `research-sop/rules/preregistration.md` (confirmation only) |
| `imbad0202/academic-research-skills`, `academic-paper-reviewer/references/statistical_reporting_standards.md` (CC BY-NC 4.0; read 2026-11-22 from the main branch) | 2026-11-22 | the idea of a reporting checklist per analysis family, and of bounded recomputation with an explicit "not computable" boundary for each check (p from a statistic and df, N from df, GRIM). The text and the family table were rewritten for IS, computational social science and NLP work, and the script is new. **Deliberately not adopted**: its fixed cutoffs and effect-size labels (this kit names no cutoff and uses the paper's own units), observed power for non-significant results, and its red flags that grade an analysis by whether it was planned, which conflict with `choose-and-freeze.md` §2. The source cites Brown and Heathers (2017) for GRIM; that paper was not opened here | `is-academic-writer/units/statistical-reporting.md`, `scripts/check_stats.py` |
| `brycewang-stanford/Awesome-Journal-Skills` | 2026-09-11 | the per-venue profile pattern: one accumulating file per venue rather than a single table | `<home>/venues/` (the template is `shared/venue-profile-template.md`) |
| `obra/superpowers` (writing-skills method) | not recorded | testing a rule by watching an agent fail without it and comply with it | `tools/pilots/README.md` |
