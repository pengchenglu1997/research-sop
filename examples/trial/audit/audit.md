# Audit of draft.md: "Short Video Use and Political Trust"

Settings: whole draft (142 words), paradigm computational-quantitative (one cross-sectional survey), Draft mode (default), no venue chosen. With no venue, nothing is graded against a calibrated bar and the venue is uncalibrated. Sentence and number figures below are descriptive only.

### Summary
- CRITICAL: 7  MAJOR: 6  MINOR: 2
- Top three fixes first:
  1. Replace the causal claims with associational ones in the title, abstract and discussion. One cross-sectional survey cannot support "causes" or "erodes".
  2. Settle the headline number (0.42 in the abstract, 0.24 in Results) and the p value. t(1202) = 2.10 gives p = .036, not .001.
  3. Remove or support the claims the paper has no evidence for: "first study", "holds in all countries", and "Regulators should limit it".
- Venue bar table: not produced. No venue is chosen, so there is no calibration set and no profile. Choosing the venue is the open item.
- Recommendation: **Major revision before submission.** There are open CRITICALs, so the paper is not ready to submit.

### 0. Argument reconstruction

| ID | Claim | Where stated | Evidence offered | Status |
|---|---|---|---|---|
| A1 | Short-video use causes lower political trust | Abstract s1 | one survey, difference of 0.24 | stated more strongly than the evidence (design is cross-sectional and associational) |
| A2 | Heavy users score 0.42 lower | Abstract s2 | Results gives 0.24 | contradicted elsewhere in the paper |
| A3 | First study of short video and trust | Abstract s3 | none | asserted without evidence (no sweep) |
| A4 | RQ1: association with trust | Intro | Results, one test | supported weakly (p misreported, one-item measure) |
| A5 | RQ2: association differs by age | Intro | none (no age analysis anywhere) | promised but never delivered |
| A6 | Short video erodes democracy | Discussion s1 | none | asserted without evidence; causal, and "democracy" is outside the construct |
| A7 | Regulators should limit it | Discussion s2 | none | asserted without evidence (a normative claim with no argument) |
| A8 | The association holds in all countries | Discussion s3 | Methods names no country; one survey | contradicted by the design |

Chain: thesis → RQs → findings → contributions does not close. RQ2 has no result. The abstract's "causes" is not what RQ1 asks, which is an association. The Discussion states three claims the Results never reached. The weakest link is the step from a single cross-sectional contrast to a causal, democratic and regulatory conclusion.

**Societal-stake check.** The Introduction opens a stake in its second sentence ("matters to regulators"). It is never reached from a finding, and the Discussion's closing claims ("erodes democracy", "regulators should limit it") are wider than the evidence carries. Stake opened but not reached through a finding: MAJOR. The conclusion lands on a policy prescription the evidence does not carry: see finding 2.3.

**Flow read.**
- The first-sentence read does not state the argument. The Results never mention age, so RQ2 stalls.
- Abstract, introduction and discussion do not carry the same claim at the same strength. The abstract says "causes", the Introduction says "associated", the Results say a difference, and the Discussion says "erodes".
- There is no contributions list and no conclusion section. The Discussion is the last section.

**Quantity ledger.**

| Quantity | Value | Claimed referent | Source | Referent verified where | Verdict |
|---|---|---|---|---|---|
| Sample | 1,204 | adults surveyed once | Abstract, Methods | no results log or script supplied | value: consistent between the two places; referent: not verified |
| Heavy-user gap | 0.42 | trust-scale points, heavy vs light | Abstract | none | value NOT ok: conflicts with 0.24 |
| Heavy-user gap | 0.24 | same | Results | none | value not checkable without data; referent not verified |
| t / df | 2.10 / 1202 | the heavy vs light contrast | Results | none | df of 1202 implies N − 2 = 1202, i.e. all 1,204 in a two-group equal-variance test, so every respondent is heavy or light. Methods never says so (does that include "moderate" users?). referent not verified |
| p | .001 | same test | Results | check_stats.py | value NOT ok: recomputed p = .0359 |
| Pilot mean | 3.50 | 25 pilot respondents | Results | check_stats.py `--grim` | value NOT ok: for a one-item whole-number scale with N = 25 a mean of 3.50 is not attainable (nearest 3.48, 3.52). Referent also unclear: the pilot appears nowhere else |
| Two-hour cutoff | more than 2 h/day | "heavy use" | Methods | none | no source or justification for the threshold |
| Survey date | March 2025 | field period | Methods | none | not verifiable from the draft |

`check_numbers.py` was not run. It needs an `--index` of results-log entries, and the project has no Evidence Map or results index. So no number has a G0 provenance record, and every number is `[VERIFY]` in Draft mode.

**Scope-claim ledger.**

| Sentence | Qualifiers | Each true? | Verdict |
|---|---|---|---|
| "The association holds in all countries." | "all countries" | The survey names no country. One survey cannot show a result in "all countries". No cross-country comparison is reported. | false universal on a load-bearing claim: CRITICAL |
| "Heavy users score 0.42 points lower." | "heavy users" | The unit (five-point scale) is given only in Methods. The comparator is not stated in the abstract. | MINOR (see 4.2) |
| "Short video is now a main source of news for many adults." | "many" | no citation | unsupported empirical claim: see 1.5 |

**Declaration surfaces.** The draft has no checklist, ethics statement, data or code statement, preregistration or AI-use disclosure. The abstract and Results disagree on the headline number, and the abstract, Introduction and Discussion disagree on whether the claim is causal. These are the contradictions to resolve. Missing declarations are an open item once a venue is chosen.

**Sloppiness ledger.**

| # | Locations | Finding | Severity | Fix |
|---|---|---|---|---|
| S1 | Abstract "0.42" vs Results "0.24" | The headline effect differs between two places. | CRITICAL | Decide which is true from the analysis output; use it everywhere. |
| S2 | Abstract "causes" vs Intro "associated" vs Discussion "erodes" | Same claim written at three strengths, with the strongest in the abstract. | CRITICAL | Write the claim at the design's ceiling everywhere (see 2.1). |
| S3 | Intro RQ2 vs Results | RQ2 (age) has no analysis. | CRITICAL | Run and report it, or drop RQ2. |
| S4 | Results "p = .001" vs t(1202) = 2.10 | The p value cannot come from this statistic. | CRITICAL | Recompute from the output (about .036). |
| S5 | Results, pilot sentence | "25 pilot respondents" appears nowhere in Methods. It is undefined, and its mean is unattainable. | MAJOR | Define the pilot in Methods, or delete the sentence. |
| S6 | Methods "heavy use" vs Results "light users" | "Light" is never defined, and "heavy" is only "more than two hours". Where do moderate users go? | MAJOR | Define every group and give each group's N. |

**Repetition ledger.** The draft is short and I found no repeated content. The one issue is the reverse: the Introduction states no contributions and the Discussion's claims have no earlier role. Nothing here is graded.

**Objection ledger.**

| # | Location | Objection | Design answers it? | Fix | Severity |
|---|---|---|---|---|---|
| O1 | Abstract, Discussion | Reverse causation (low-trust people may prefer short video). | No. One cross-section. | State as the limit of the design, or add longitudinal or instrument data. | CRITICAL (inside A1) |
| O2 | Results | Confounding: age, education, partisanship, general media use. | No covariates reported. | Report adjusted estimates, or write the claim as unadjusted. | MAJOR |
| O3 | Methods | One-item trust measure: validity and reliability unknown. | No. | Say so; cite validity evidence or use a multi-item scale. | MAJOR |
| O4 | Methods | Self-report of daily hours is noisy and biased. | Not addressed. | Name as limitation. | MAJOR |
| O5 | Methods | Online survey sample: no sampling frame, mode or weighting stated. | Not addressed. | Describe recruitment and representativeness; bound the claim. | MAJOR |

### 1. Macro logic

| # | Quoted text / location | Finding | Severity | Fix |
|---|---|---|---|---|
| 1.1 | Intro: "RQ2, does the association differ by age?" | RQ2 is promised and never answered; no age variable appears in Methods or Results. | CRITICAL | Deliver an analysis or cut the RQ. |
| 1.2 | Whole draft | No Related Work or literature of any kind. There is no "what is known", no gap and no citation, so the reader cannot judge what the contribution adds. | MAJOR | Add the known and the gap to the Introduction (the intro chain needs both). |
| 1.3 | Whole draft | No contributions statement, so no contribution maps to a section or exhibit. | MAJOR | Add one sentence naming the finding and its size. |
| 1.4 | Whole draft | No Limitations or Conclusion. The boundary on the claim exists nowhere. | MAJOR | State the design's limits in the Discussion, beside the claim. |
| 1.5 | Intro s1: "Short video is now a main source of news for many adults." | Empirical claim without a source. | MAJOR | Cite a measured source, or remove the claim. |
| 1.6 | Intro: "matters to regulators" | The stake is opened thinly, and no named group acts on the finding. | MAJOR | Name who acts and what they believe that the finding corrects. |

### 2. Evidence and claims

| # | Quoted text / location | Finding | Severity | Fix |
|---|---|---|---|---|
| 2.1 | Title and Abstract: "short-video use causes lower political trust"; Discussion: "erodes democracy" | G5b claim ceiling. One cross-sectional survey supports an associational verb only. "Causes" and "erodes" are causal. | CRITICAL | "is associated with lower trust" in the abstract. State that direction and confounding cannot be separated. |
| 2.2 | Abstract: "This is the first study of short video and trust." | Novelty audit, draft mode (below). The "first" claim has no documented sweep, and I ran none. | CRITICAL | Delete the sentence, or support it with a documented search and write what is new in measured terms. |
| 2.3 | Discussion: "Regulators should limit it." | A policy recommendation from an unadjusted association in one sample. It is also G5, which says claims stay inside the construct. Nothing measured shows harm. | CRITICAL | Remove, or argue it from evidence the paper holds and bound it. |
| 2.4 | Discussion: "The association holds in all countries." | False universal, no country data. | CRITICAL | Delete. State the population actually sampled. |
| 2.5 | Results: "t(1202) = 2.10, p = .001" | `check_stats.py`: inconsistent. t = 2.10 with df = 1202 gives p = .0359. No rounding reconciles it. | CRITICAL | Fix at the source (the analysis output), then enter it. If .001 is right, the t statistic is wrong. |
| 2.6 | Results: "difference = 0.24" | Reported with no interval, no SD, no group Ns and no effect size (items 1 and 2 of statistical-reporting §1). Effect reported without uncertainty is MAJOR. | MAJOR | Give each group's N, mean and SD; the difference with a 95% interval. |
| 2.7 | Results: "Among 25 pilot respondents the mean ... was 3.50" | GRIM: unattainable. It is also an unrelated number with no role in the argument. | MAJOR | Delete, or define the pilot in Methods and recheck the mean. |
| 2.8 | Methods | Test variant not stated (df 1202 implies an equal-variance independent t-test). No covariates, no missing data, no software. | MAJOR | State them (statistical-reporting §1 and §2). |
| 2.9 | Abstract "first study" and headline | Novelty (draft mode, run without retrieval): the headline is also the weakest claim. Heavy short-video use being tied to lower trust is the kind of result a reader of the political-communication field would predict from the media-malaise literature, so the new axis is only the medium. Without a discriminating condition, I read it as "predicted" until an opened-text search says otherwise. This is my reading from memory, unverified. | MAJOR (provisional) | Search with a documented sweep; add a design that separates short video from other media, or reframe the contribution as a measurement or dataset. |

**Novelty audit status.** The claim inventory is the title, the abstract's three sentences and the discussion's three sentences. The headline row (a meta-review's one sentence) is "heavy short-video use is associated with lower trust". The abstract, title and Discussion name different claims (causal, first-of-its-kind, democratic erosion), so the headline is itself unclear: MAJOR by the audit's own rule. The blind adjacent-field filing needs a headless process via `isolated_run.py`, and the closest-results table needs retrieval. You asked for no sub-agents and no web, so neither ran. Every row is "unverified" and no claim is graded. This audit gives no novelty verdict.

### 3. Writing details

| # | Quoted text / location | Finding | Severity | Fix |
|---|---|---|---|---|
| 3.1 | Discussion s1–s3 | All three are assertions with no reasoning, no number and no link to a finding. The Discussion restates no finding before interpreting it. | MAJOR | Open with the finding and its size, then interpret within what the design separates. |
| 3.2 | Abstract | It has no background, no stake clause and no design sentence. Its numbers are the only quantity words; the one finding has no comparator. | MAJOR | Phenomenon, question, design, finding with size and direction, one boundary, stake. |
| 3.3 | Whole draft | At 142 words the draft is a skeleton. Section proportions (Discussion 9.9%) are descriptive only with no budget. | MINOR | Fill out after the argument is settled. |

### 4. Register and grammar

| # | Quoted text / location | Finding | Severity | Fix |
|---|---|---|---|---|
| 4.1 | "We survey 1,204 adults once and show that" | "show that ... causes" is claim inflation (prose-bans). | covered by 2.1 | — |
| 4.2 | Abstract: "Heavy users score 0.42 points lower." | No scale, no comparator, no definition of heavy in the abstract. | MINOR | "Users above two hours a day rated trust 0.24 points lower on a five-point scale than lighter users." |
| 4.3 | Sentences | The longest sentence is 17 words; none exceeds 40. Prose is plain. No banned-lexicon terms and no em-dashes found. | none | — |

### 5. Exhibits and format
The draft has no tables, figures or captions, so no exhibit carries any claim. A contribution with no exhibit would be MAJOR at a conference. No venue is chosen, so page limit, template, anonymization, reference style and AI-use disclosure were not checked. The draft has no references at all.

### Lexicon and em-dash scan
Whole text scanned (142 words, one pass, not chunked): 0 banned-lexicon hits, 0 em-dashes.

### Scripts run
- `sentence_metrics.py`: descriptive only (no budget). 12 body sentences, mean 8.8 words, none over 40. Results has 3.0 numbers per sentence and none with five or more.
- `disc_screen.py`: Discussion is 14 words; negation and hedge rates are 0.00, so there is nothing to screen. With no calibrated venue, the screen is descriptive. **Note:** the zero calibrated-verb rate is itself the finding. The Discussion hedges nothing.
- `section_lengths.py`: table above; no budget, so no grading.
- `check_stats.py`: 1 statistic read, 1 inconsistent (2.5). `--grim 3.50 25`: not attainable (2.7).
- `check_numbers.py`: not run (no results index exists).
- `find_calibration.py`: not run (no venue).
- `isolated_run.py` (novelty blind filing): not run (no sub-agents allowed).
- Citation verification: nothing to verify; the draft has no citations.
- Retrieval-grounded nearest-works check: not run (no web access allowed). The absence is stated here as the integrity gate requires.

### Report

**Outcome:** The draft is not ready to submit. It has 7 CRITICAL findings (causal claim, "first study", policy claim, "all countries", RQ2 never answered, headline number conflict, and a p value that does not match its t statistic) and 6 MAJOR. The novelty audit did not run because it needs a headless filing and retrieval, so I make no novelty judgement. No venue-specific checks were possible.

**Needs you:**
1. Choose a target venue (or a shortlist). Default: the paper stays venue-neutral and the audit has no calibrated bar.
2. Read the analysis output and confirm the true difference (0.24 or 0.42), the t statistic, the p value, the group Ns, and what the 25-person "pilot" is. Default: all numbers stay `[VERIFY]`.
3. Decide on RQ2. Run an age analysis or cut the question. Default: it stays flagged CRITICAL.
4. Say whether you want the novelty audit run later with a headless filing and retrieval. Default: not run.
5. Optional: a cold read of the abstract and Introduction by someone outside the project. A model cannot un-read text, so my recall test is only a proxy.

**Decided without you:**
- Mode = Draft; paradigm = computational-quantitative; venue = none; no RESEARCH_STATUS.md found, so Scope-settle defaults applied, and `/research-sop:kickoff` would set up tracking.
- Counted "causes", "erodes", "first study", "all countries" and the policy line as CRITICAL for overclaim, not as style.
- Treated the 25-person pilot figure as an error in the draft, not as a number from another study.
- Graded nothing against a venue profile, and treated all sentence and number figures as descriptive.

**Record:** `<trial>/audit2/audit.md` (this file). draft.md was not changed.
