# Paper logic chain: the contribution spine, the IS thinking template and five consistency checks

Run at the Phase 5 entry (before the spec-abstract) and at the draft-freeze gate; the spine (§0)
is first sketched at Phase 0, when the brief freezes, and filled from the results at Phase 5. A paper whose argument links all hold is easy for a reviewer to accept; if one link fails, the parts look unrelated, however sound each part is when read alone. The HKUST `tech-paper-template` does this for
technique papers with modules; this is the same discipline with IS parts.

## 0. The contribution spine (fill first)

A paper's contribution is a belief it corrects, not a measurement it reports. Before the
thinking template (§1), and before any spec-abstract, fill one card in the researcher's
words and keep it with the draft as `outputs/spine-card-<date>.md`. A field that cannot be
filled is written MISSING, with what would fill it; it is never invented. When the target
venue's profile has a "Contribution pattern" section, read it first.

| Field | Question |
|---|---|
| 1. Belief | What do people believe or rely on that the headline would correct? Who holds it (a law, a platform, a professional practice, a research community, a public narrative), and what do they do because of it? Cite where it is stated. |
| 2. Own terms | By what measure does the system, rule or practice claim to succeed, and does it pass? This is the credit, stated before the gap. |
| 3. Purpose terms | What is that measure meant to stand for? Measured that way, what does the study find? |
| 4. Gap | The distance between 2 and 3 in one sentence, with its size (for a qualitative strand, its prevalence or scope). |
| 5. Mechanism | Which choice produces the gap: a definition, a metric, a default, a data construction, a rule? Give the one sharpest case that shows it. A mechanism the design does not test is marked as an interpretation. |
| 6. Name | A short name for the gap that others could reuse. It counts against the venue's term budget (`<plugin>/rules/writing.md` §2, "Term budget"). |
| 7. Usable thing | What someone can do differently because of the paper: a method, a metric, a design change, a policy, a right, a demonstrated alternative; or "the corrected belief itself" when nothing else follows. |
| 8. Stake | The people affected, as a concrete type of person; the actor who can act; the field whose belief changes. |
| 9. Takeaway | One plain sentence that a reader outside the field could repeat after one read. |
| 10. Roster | Each finding the paper reports, labelled by its job (below). |
| 11. Reach | Why the finding matters beyond the setting observed: the condition or mechanism that carries it to settings not studied, one such setting where it predicts an outcome, and what would make it fail there. It is an interpretation unless the design tests it, and is written as one; the headline still stops at what the design measures. A headline true only of this platform, model, dataset or system, with no reach, is a measurement, not a contribution. The reach stays inside the design's claim ceiling (`identification-and-access.md` §4): a reach from system outputs to people states the pass-through as an assumption. By contribution type, first the one most papers in computational social science and the other social sciences make: an empirical study's reach is theoretical, a generalization to theory rather than to a population. It names the social process or mechanism the finding shows, the theory or debate that explains that process, and what the finding changes there (support where the theory was untested, a scope condition, a revision, or a decision between rival accounts), so that the theory, so changed, predicts an outcome in another social setting. The platform, model or dataset is then the site where the process is observed, not the object of the claim. This includes an audit of a model, platform or algorithm whose outputs reach people: its social process is the one the system takes part in (for example, how advice sorts people into occupations, or how a ranking decides which works are seen), and its theory is the one that explains that process; another model, task or platform is a second site, not a reach. The step from system outputs to people is stated as an assumption unless the design measures it. Then: a dataset's reach is the questions it opens that existing data could not answer; an artifact's, the class of users, tasks or settings its design principle serves beyond this prototype; a qualitative study's, transferability (the named settings and the conditions that carry the account there); a reproduction's, what the result means for the work that relies on the original; a method paper's, the other tasks or data it should hold on. |

Fields 2 and 3 apply when the study tests a system, rule or practice against its purpose.
When the study measures something not measured before, or tests a theory directly, they
read "n/a: <why>", and field 1 names the belief the measurement or test changes.
A method paper (`<plugin>/shared/review-severity-and-paradigm.md` §2) fills field 1 with the field's working belief
it changes: the best result reached on a named task, a practice treated as necessary,
or what a benchmark is taken to measure, with where that belief is stated. Fields 2 and
3 read n/a unless the paper tests a system against its purpose; field 4 is the size of
the change (the improvement, or the benchmark's blind spot); field 5 names the component
its ablation isolates; field 8 keeps its three levels, the people affected being those
who rely on the task's output, not its researchers.

**Finding roster.** Every finding in the abstract, Introduction, Results prose or
Discussion does one job:
- *headline*: the gap (field 4);
- *credit*: the system meets its own terms (field 2), stated before the headline;
- *mechanism*: why the gap exists (field 5), stated after the headline;
- *boundary*: where the claim stops;
- *alternative*: evidence that it could be otherwise.

A finding with none of these jobs goes to a table or an appendix. The roster orders
findings by their job in the argument, never by when they were found: a finding the design
supports is weighed for the headline as SOP Phase 5 item 1 says, and is never demoted for
having been found in the data (`<plugin>/rules/insight-card.md`).

**At Phase 0** the card is sketched from the design, before any outcome data: fields 1 (with
where the belief is stated), 5, 9 and 11, each marked planned. The Phase 0 gate checks the
sketch (`<plugin>/rules/gates/phase-0.md`), so the contribution is decided while the design
can still change.

**Checks,** graded with those of §2:
- field 1 MISSING or without a holder: the paper reports a measurement (MAJOR);
- field 1 names a belief the closest work's field already rejects, so the headline is
  what that field would predict (`novelty-audit.md` T2): a straw belief, read as MISSING
  (MAJOR);
- field 5 MISSING, with no mechanism even marked as an interpretation (MAJOR);
- field 11 MISSING, a reach that only restates the observed setting or names only a second
  site (another model, platform, dataset or category), or a reach whose
  carrying mechanism is the closest work's own result (`novelty-audit.md` T2), which
  reads as MISSING: MAJOR at the Phase 0 sketch; CRITICAL at Phase 5 (the paper is a
  report of its own setting), and MAJOR at Phase 5 when the reach is stated but the
  design carries none of it (no test, second setting or varied condition bears on it);
- the takeaway cannot be stated without a qualifier, or differs from the abstract's claim
  (MAJOR);
- field 8 names no person or group (MAJOR; it is the who of the societal stake every paper
  lands on: every paper lands on one, and `is-academic-writer` writes it);
- a finding outside a table or appendix with no roster job (MINOR each).

Example (synthetic): a school district's assignment algorithm meets its fairness target,
equal offer rates across groups (own terms, met), yet families in two districts are offered
schools beyond a 45-minute commute three times as often (purpose terms: access). The metric
counts offers, not reachable offers (mechanism: a metric choice); name, "offers without
access"; usable thing, a reach-weighted metric; stake: families without a car, the school
board, fairness auditing. Takeaway: the algorithm gives everyone an offer, not everyone a
school they can reach.

## 1. The thinking template

Fill every cell in the researcher's words; a cell that cannot be filled is a gap with a
severity, not a sentence to invent.

| Stage | Content contract |
|---|---|
| Research background | 60–100 words; the phenomenon and 3–5 representative works with what each shows |
| Limitation 1 / 2 / 3 | at most three, each "prior work X does not handle Y", or "rule, system or practice X falls short of its purpose Y" (spine fields 2-3), each at L1 evidence |
| RQ / goal | one sentence per RQ, quotable; the angle in one sentence |
| Threat 1 / 2 / 3 | what makes answering hard: identification, measurement, data (mechanism-level, not generic) |
| Design topic sentence | under 25 words: what the study does, on what, to answer what |
| Design element A / B / C | the analysis or data construction that meets each threat, one to one |
| Finding 1 / 2 / 3 | one sentence each, with the exhibit that carries it and its status (FINDING / RAW; a finding the card did not name also records its design-support check) |
| Contribution 1–4 | each names a specific finding, deliverable, or method and the section that delivers it |
| Societal stake | spine field 8 (the public-scale question the paper serves, and who it reaches); plus the path: which finding bears on it and how far the evidence carries the claim |

Weak-filling tells: "extensive analysis", "comprehensive evaluation", "novel framework",
contributions that restate RQs, a threat copied from another paper's intro, a finding
without an exhibit.

## 2. Five consistency checks (every failure is CRITICAL)

1. **Limitations → RQ / goal.** Each limitation is addressed by an RQ or the goal; the goal
   does not answer a limitation the intro never raised. Failure: the contribution answers something other than what the introduction raised, so the opening question is left without a reply.
2. **RQ → threats.** Each threat arises from actually answering this RQ on this data; if the
   naive design would work, the threat is invented, and the contribution is smaller than
   imagined.
3. **Threats → design elements.** One to one. Element without a threat: unmotivated
   complexity. Threat without an element: a difficulty that the introduction raises and that no design element handles is an unanswered promise to the reader. One element for several threats: usually the threats collapse into one.
4. **Design and findings → contributions.** Each contribution is delivered by a section and
   an exhibit; each finding worth claiming appears in the contributions. Each contribution
   sentence is true of the numbers the Results give: a contribution phrased as a contrast
   ("X, not Y") is checked against the size of Y. Contributions are listed in the order of
   how strongly the design carries them, with the one the design wins outright first. Each
   states what the reader gets (a finding, a measure, a practice); "the paper names" or
   "highlights" a gap is framing, not a contribution. A contribution with no delivery is
   the chain break reviewers quote.

5. **Findings → societal stake.** The stake is reachable from at least one finding by a
   stated inference with the hedge the evidence earns, and the stake is the same question
   that motivated the RQ (opening and closing name the same stake). At a venue that
   excludes purely hypothetical concerns, at least one link of that path is observed by the
   study (the actors, texts or behaviour the stake names), not only argued. Failure: a stake
   asserted that no finding bears on (grandiose widening); a stake missing (the paper
   stops at the disciplinary result); or an opening stake and a closing stake that differ
   (the paper changed its mind about why it exists).

Common breaks: invented threats (fails 2); orphan design elements (fails 3); vague
contributions (fails 4); stake unreachable or absent (fails 5); goal drift (the goal cell differs from what the Results actually
answer; re-read the goal after filling the findings); limitation–contribution
short-circuit (a contribution that addresses no limitation).

## 3. From template to draft

The filled spine and template are the input when `is-academic-writer` scaffolds the paper
(the spec-abstract is written from the spine's takeaway and roster) and checks the
Introduction's logic chain.
Fix all five checks before any Introduction prose exists. Any change to numbers, construct
names, or thresholds after this point runs the SOP change-propagation checklist across the
document chain.
