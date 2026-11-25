# Data access and identification feasibility

A large part of what makes classic IS and economics papers persuasive is not cleverness but
**access**: licensed retail panels, platform-internal logs, administrative records, the
ability to run the treatment. Their identification strategies are built on that access and
do not survive without it. When the strength of an anchor paper's design rests on data the
project does not have and cannot buy, the design cannot be reproduced, however well it is
understood.

Two errors follow, and this file exists to prevent both.

**Borrowing a design we cannot run.** Citing a privileged-access paper as the model, then
presenting a matched comparison on public data as if it delivered the same estimand. A
methods reviewer who knows that paper asks one question and the framing collapses.

**Conceding too much.** Abandoning a good question because the canonical design is out of
reach, or writing our own data up as a weaker version of theirs. Different access is not
lesser access: another setting may remove a confound the canonical one contains, cover a
population or a period it misses, or escape its selection. Those are identification
affordances the canonical data do not have. The honest move is not apology, it is naming
the different estimand our access makes available.

## 1. Access tiers

What a design needs, and what we have, stated in the same vocabulary.

| Tier | What it is | What it buys |
|---|---|---|
| T0 | public aggregate (published rankings, counts, summaries) | description, trends, composition |
| T1 | public record-level, with identifiers (open data, catalogues, APIs) | linkage, panel construction, event studies on observable events |
| T2 | institutional partner data (a city agency's service records, a repository's logs) | population coverage in one setting, long panels, internal validity from setting-specific shocks |
| T3 | licensed proprietary (retail scanner panels, market research) | market-wide outcomes, price and promotion variables, commercial counterfactuals |
| T4 | platform-internal (server logs, ranking internals, experiment infrastructure) | mechanism, exposure, assignment |
| T5 | we run the treatment (field or lab experiment) | randomization |
| TP | primary data the researcher collects (interviews, surveys, observation, diaries, field notes) | first-hand accounts and practices in participants' own terms; constructs measured as designed; depth in a chosen sample rather than population coverage |

TP sits beside the T0–T5 scale rather than on it: it combines with any other tier (a survey
of a partner platform's users is TP with T2), and its claim ceiling follows the sample and
the design (§4).

The project's own tier is recorded in project profile §access_tier and re-checked whenever
a new source is added. A fact no file holds follows `<plugin>/rules/decision-rights.md` §3:
an empty field takes default D-ACCESS.

## 2. The anchor-paper access audit

Run in Phase 1 for every paper whose design we might borrow or whose finding we position
against. One row each, in the related-work matrix:

| Field | What to record |
|---|---|
| Access tier | T0–T5 or TP, and the specific source |
| What the access bought | the identification move it enabled, in one sentence: the comparison, the variation, the counterfactual |
| Can we match it | yes / partly / no, against our own tier |
| Closest design on our access | the substitute, from §3, or "none" |
| Claim ceiling that follows | the strongest verb our version earns (§4) |

"No" is a finding, not a defeat. A design we cannot match is exactly the place to say what
our access does instead.

## 3. The substitution ladder

When the canonical design is out of reach, work down this list and stop at the first rung
our data actually supports. Each rung is honest at a different claim ceiling.

1. **A natural experiment inside our own data.** An outage, a policy change, a catalogue
   migration, a staggered rollout, a closure. Our setting's own shocks are the cheapest
   identification available and nobody else has them.
2. **The setting's distinct affordance as the identification.** Where our setting removes
   a confound the canonical setting contains (price, promotion, purchase selection), that
   removal *is* the design. State the estimand this yields and why it is interesting on
   its own terms, not as a proxy for theirs.
3. **Threshold, near-miss, or bunching designs**, when our data contains a rule or a cutoff.
4. **Matched comparison with pre-registered survival rules**, plus sensitivity analysis
   that reports how strong an unobserved confounder would have to be. Honest about what it
   cannot separate, and it must say so in the Methods section, not only in Limitations.
5. **Association, stated positively**: "we estimate the association between delay and
   replies, holding board, hour and period fixed", with the causal question named as
   open. Never "we cannot establish causality" as a standalone confession.
6. **Drop the claim, keep the question.** It goes to the future-work buffer with its
   design preserved, and with a note on what access would unlock it. A collaboration or a
   data request may make it available later.

## 4. Claim ceiling by design

The verb a design earns. It works beside the hedge
ladder (`<plugin>/shared/hedge-ladder.md`).

| Design available | Strongest honest verb | Never |
|---|---|---|
| Randomized, we assigned | "causes", "the effect of X on Y is" | — |
| Natural experiment with credible parallel trends | "raises", "the effect is", with the assumption named | causal language once the pre-trend fails |
| Threshold or near-miss | "among units near the cutoff, X raises Y" | generalizing beyond the cutoff neighbourhood |
| Matched comparison with sensitivity reported | "is followed by", "is associated with, and an unobserved confounder would need strength S to explain it away" | "causes", "leads to", "drives" |
| Panel association with controls | "is associated with", "co-moves with" | any causal verb, including implied ones ("the delay effect") |
| Descriptive | "we observe", "the pattern is" | "effect", "impact", "influence" as nouns |
| System output only (what a model, ranker or agent emits; no person-side outcome) | "the model recommends", "the ranking places", "exposure to" | "users choose", "concentrates attention", "shapes opinion"; pass-through from exposure to choice is measured, never assumed |
| Interviews or observation (TP), chosen sample | "participants describe", "n of N participants", transferability to named settings (`preregistration.md` §2, qualitative block) | frequency words beyond the sample ("most users"), statistical generalization |

The noun forms leak causality as readily as the verbs. "The delay effect" asserts what
"delay is associated with" declines to assert; pick deliberately.

## 5. How to cite a privileged-access paper

Name the access in the sentence that cites it. For example, "Author (Year), working with
licensed retail sales data, estimates..." does three things at once: it is accurate, it
pre-empts the reviewer's question about why our design differs, and it sets up our own
contribution as a different estimand rather than a weaker attempt at theirs. A citation that omits the
access invites the comparison on their terms.

The Related Work paragraph that positions against such a paper ends by naming what our
access makes possible that theirs did not, not by apologizing for what it lacks.

## 6. Where this runs

| Phase | What happens |
|---|---|
| 0 | the project's own access tier is recorded in project profile §access_tier; an RQ that needs a tier we do not have is rewritten now, not defended later (idea audit F6, F7) |
| 1 | the anchor-paper access audit, into the related-work matrix |
| 2 | design feasibility: every borrowed design is re-derived for our tier, the substitution ladder is worked, and the claim ceiling is written into the pre-registration before results exist |
| 4 | the gauntlet's boring-explanation step inherits the ceiling: a matched design cannot conclude what only a randomized one could |
| 5 | framing per §5; the ceiling governs every verb; Methods states plainly what the design cannot separate |
| review | a methods reviewer is charged with exactly this question; expect it and answer it in the text first |
| closure | a claim resting on an identification we do not have is an `E-SCOPE` hold and reopens revision |
