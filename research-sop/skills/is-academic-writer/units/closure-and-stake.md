# Argument closure and the societal stake

Job: Hard rules 8 and 9 in full: one home per role, the argument closing in the abstract, introduction and discussion with its chain of links, and every paper landing on a societal stake, with the data-essay and method-paper mappings.

## 1. The argument closes in the abstract, introduction and discussion (hard rule 8)

**Readable, coherent, economical, by construction.** Each claim has at most one home per
role (announced, promised, shown, interpreted, closed) and no role twice; each objection
is answered once, where the design answers it, never inline inside a claim or before the
reader could raise it; each motivation is stated once (the Discussion may deepen it, not
restate it); each paragraph makes one step and passes the deletion test; the topic
sentences of a section, read alone, state the argument with no gap and no repeat. The
claim placement map (`placement-map.md`) fixes this before any prose; the coherence
items of `final-pass-checklist.md` and the ledgers of `review-argument-ledgers.md` check it.

**The argument closes in the abstract, introduction and discussion.** A second, stricter
rule sits on top of the placement map, and it decides whether the paper is legible at all:
every link in the reasoning chain, starting from the contribution spine
(`<plugin>/rules/spine-and-logic-chain.md` §0), is present in at least one of the abstract,
the introduction or the discussion. The evidence for a link may live anywhere; the link
itself may not. Methods, Results and appendices hold the detail that lets a reader verify
the argument, not the argument: a link that exists only in Methods, a robustness table, an
appendix or Limitations is hidden, and the reader assembles a weaker argument from the
corners.

The chain, and where each link is delivered:

| Link | Delivered in | The failure when it is not |
|---|---|---|
| The phenomenon and why it matters | abstract, intro opening | the reader supplies their own reason to care, usually a weaker one |
| The belief the finding corrects, and who acts on it | abstract, intro | the finding reads as a measurement, and no reader knows who should care |
| What is known | intro | the contribution looks smaller or larger than it is |
| The gap, as a fact about the world (a rule, system or practice measured against its purpose) or about the literature | abstract, intro | the paper reads as a topic, not a problem |
| The RQ | abstract, intro | the reader guesses the question and judges the answer against the wrong one |
| The design, in one sentence, and what it does not separate | abstract, intro, discussion | the reader assigns a credibility the design does not have, in either direction |
| The finding, with its direction and comparator (its magnitude where venue profile §param `findings_magnitude` asks; for a qualitative strand, its theme and scope) | abstract, intro contributions, discussion | the contribution is scored as absent |
| Why the finding is not the boring explanation | discussion | the reviewer proposes the boring explanation themselves and it lands harder |
| The boundary on the claim | discussion, not only Limitations | an unacknowledged boundary found by a reviewer costs more than one the authors named |
| What it means, and the societal stake | discussion, conclusion | the paper stops at a result and the reader asks why it was done |

**What "hidden in a corner" looks like**, concretely. Each of these is a real link that
exists somewhere in the paper but not on the chain, and each reads to a reviewer as a hole:

- the design choice that makes the claim credible appears only in Methods;
- the reason a rival explanation fails appears only in a robustness table or an appendix;
- the scope condition the claim depends on appears only in Limitations;
- the definition the claim rests on appears only in the Data section;
- the number that makes the contribution worth anything appears only in a table;
- the connection between an RQ and a finding is never stated, only implied by the order of
  the sections.

**This is not repetition.** The five roles still allow one appearance each. What this rule
adds is that the appearances in the abstract, intro and discussion must carry content
rather than point at it (`coherence-and-economy.md`, "Each appearance is
self-sufficient, never a pointer"): a link delivered as "see Section 4" is not delivered. The detail
stays where it belongs; the sentence that makes the link stands in the three sections.

Where closing the argument and keeping the abstract readable pull apart, `readability.md`
decides: the link moves to the introduction. Before every submission the standalone-argument
test checks this rule (how it is run and graded: `review-readability-tests.md`); at a
conference a failure blocks (`<plugin>/shared/two-section-read.md`).

## 2. Every paper lands on a societal stake (hard rule 9)

**Every paper lands on a societal stake.** Beyond the disciplinary result, the paper
   names the public-scale question it serves (an LLM-evaluation paper on legal
   advice lands on who is left with a wrong answer; a
   moderation-log paper lands on what public discussion looks like once
   a platform removes part of it); it is the research motive and the conclusion's
   landing point, and it is mandatory on every placement map. The abstract names it in one
   plain clause (`readability.md`). In the body it appears exactly three times, in
   three roles: opened in the Introduction's first paragraph in one sentence (move 1,
   developed in the stakes move), reached in Discussion from a named
   finding with the hedge the evidence earns, closed in the last paragraph of the
   Conclusion, the same stake, bounded. It is never a fourth motivation paragraph, never a
   "broader impacts" bolt-on, and never wider than the evidence carries; the hedge ladder
   applies to the inference from finding to stake. A draft
   without it is not finished; a stake the findings cannot reach is an overclaim, not a
   stake. **Data-essay mapping.** At a venue whose required sections have no Discussion
   and no Conclusion (venue profile §param `required_sections`; Post45 DC), the stake has
   two roles, not three: opened in the first paragraph of Significance and Context, and
   reached in Ethical Considerations or Versioning from what the data do and do not
   support. There is no closing role, and a contents abstract carries no stake clause
   (§param `abstract_moves`; `section-title-abstract.md` "Data-essay variant"). The audit's
   stake check (`review-argument-ledgers.md`) grades those two roles and nothing more.
   **Method-paper mapping.** A method paper (`<plugin>/shared/review-severity-and-paradigm.md` §2: its contribution
   is a method, model, training recipe or benchmark; an evaluation or audit of models is
   not one) keeps the stake and all three roles. Its stake is the public consequence of
   the task: the people who rely on the task's output and what the improvement, or the
   corrected benchmark, changes for them. The task's own researchers and practitioners
   do not count, so stopping at the field is still CRITICAL. The Introduction opens
   inside the task's phenomenon (a concrete failure or need that matters to those
   people), and the Discussion reaches the stake from the measured gain, bounded to the
   tasks and settings tested. A design or artifact paper reads this mapping too: its
   stake is the people the artifact serves and what it changes for them.
