# Output format of an evaluation

Job: The sections an evaluation is delivered in, from the distillation to the verdict and the top three actions.

### 0. Distillation (when the distillation ran)

The block in `choose-and-freeze.md` §4: the path (full, logged,
or full by override), seed, candidate cards, W1–W6 and D1–D6 grades, kill-test
results, and either the chosen topic with the four brief sentences
(data role, case reason, stake bearer, gap) or, on the logged path, the
best cut and the condition for reopening it. On the logged path, stop
after this section.

### 1. Who cares, and the first impression
The stake test first (`first-impression.md`; the rule is `<plugin>/rules/idea-audit.md` §0):
The rows, in the form that rule's "Shown every time" asks for:

| # | Line | Answer |
|---|---|---|
| 1 | Who is affected, outside the sub-field, and who can act | ... |
| 2 | What they do today | ... |
| 3 | What changes, by the direction of the result | if the headline holds ...; if it does not ... |
| 4 | The social question (the process, and the public question) | ... |
| Check | Can the design move line 3 | yes: the observation that would / no / MISSING |
| Result | Stake test | passes / fails on <row>: <F4, Hold; or F6 or F3 MAJOR, Hold; or F6 or F3 CRITICAL, Reject and Pivot>; the output then ends with sections 2 and 7 |

Then, only when the stake test passed (after a Hold or a Reject, nothing below is written):
- One-sentence story: <...>
- Belief corrected, and who holds it: <...>
- Reach beyond the setting (spine field 11): <the social process, the theory or debate it changes, and a setting where the changed theory predicts an outcome | MISSING: second site | MISSING: restates the setting>
- Paper type: <new question | new evidence | new instrument | new dataset | new explanation>

### 2. Flaws and what would answer them

| # | Flaw | Severity (CRITICAL / MAJOR / MINOR) | What would answer it |
|---|---|---|---|
| ... | ... | ... | ... |

### 2b. Venue fit and prior work

Between the flaw table and the capacity table, the blocks in this order; delivered
alone, as the venue-fit report, this section is the whole output. Keep its prose under
about 600 words; the tables are exempt from that budget (they carry the URLs and DOIs,
typically 20–30 rows) and the prose carries the judgment.
- Retrieval status: <tools used, date; searches that failed>
- Venue reconnaissance: <one table per venue, with URLs: scope, exclusions, timeline, policies, 5–10 recent papers>
- Closest prior work: the table of `<plugin>/shared/closest-work.md`, every column
- Similar venues and exemplars: <2–4 venues, exemplar papers with URLs, timeline, framing difference>
- Fit matrix per venue (contribution type / topic / method / data / exclusions / timeline → Green, Yellow, Red) and overall grade
- Positioning gaps: <one sentence per closest work>
- Improvement advice (ranked, 3–6): <each naming the paper or policy that motivates it>

### 3. Capacity and window

| Item | Given | Judgment |
|---|---|---|
| Hours a week | ... | ... |
| Skills and access | ... | ... |
| Window | ... | ... |
| Estimated finish | ... | ... |
| Match (Green, Yellow, Red) | ... | ... |

### 4. Scores by dimension

Ruler used: <name of the ruler>

| Dimension | Score | The researcher's words that support it | Change that would raise it |
|---|---|---|---|
| `<dimension>` | ... | ... | ... |

### 5. Ambition probe

| Question | yes / partial / no | Support |
|---|---|---|
| Belief at risk | ... | ... |
| Walked-around problem | ... | ... |
| New opening | ... | ... |
| Questions redrawn | ... | ... |

Total: `<0-8>`. Reading: <none | possible | strong> (`ambition-probe.md` §2)

### 6. Feasibility risks

| Risk | Level | What lowers it |
|---|---|---|
| Compute | ... | ... |
| Data | ... | ... |
| Engineering | ... | ... |
| Timeline | ... | ... |

### 7. Verdict

**<Strong Accept | Accept with Revisions | Hold: stake open | Reject and Pivot>**
*(the rationale names the stake of section 1 before any score; after a Hold whose rest
the researcher asked for, the conditional line of `<plugin>/rules/idea-audit.md` §3 goes
directly under the verdict)*
*(high scores on mechanism alone: append "promising, test first")*

The first three things to do, in order:
1. ...
2. ...
3. ...
