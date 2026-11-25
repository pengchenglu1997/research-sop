# What professional prose does

Job: The positive spec of paper prose (assert, ground, verbs, citations, hedge calibration, fairness to prior work, statistical reporting, tense), non-native patterns and a worked example.

## 1. Positive spec — what professional IS prose does

### Assert, don't announce
Topic sentences state findings or claims. "We examine the relationship between delays and
replies" is a schedule; "Posts held for an hour draw fewer replies" is a sentence a
reviewer remembers.

### Ground every generalization in a specific
Numbers, named systems, named datasets, concrete findings. "Prior work has explored algorithmic
curation" is dead; "Author and Author (Year) show that a one-hour hold costs a post about a fifth of its
replies" is alive. If the specific isn't available, insert `[VERIFY: ...]` rather than staying vague.

### Verbs carry the argument
Run a nominalization audit: "the implementation of the filter led to an improvement in precision"
→ "filtering improved precision." Prefer verbs with direction (rises, drops, concentrates,
excludes) over existence verbs (is, has, shows the presence of).

### Citation integration
- Author-prominent when the finding matters *as that author's*: "Author (Year) treats moderation as
  a form of editing."
- Parenthetical when the claim is field consensus: "(Author Year; Author Year)."
- Vary the two; a paper that only does one reads as generated or as ESL.
- No cite-dumps: >3 citations on one clause need differentiation or trimming.
- Every cited paper should appear at least once with a specific attribute (its data, method, or
  number) — never only as a list member. This is the prose face of the SOP's PDF-in-hand rule.

### Hedge calibration
The hedge ladder, keyed to how much evidence stands behind a claim, is `<plugin>/shared/hedge-ladder.md`; with `prose-bans.md` §1 it is the reference for verb strength.

### Fair to prior work

Describe earlier studies as their authors would accept; reviewers are often the authors. Instead of "previous work ignores
small forums", state the difference precisely: "Author (Year) measures the
effect of delay on a platform where ranking co-varies with delay; a
chronological forum removes ranking." A precise difference is stronger than a
dismissal and survives the close read.

### Statistical reporting
- Effect size + uncertainty, then significance: "β = 0.42 (95% CI [0.31, 0.53])", not "p < .05" alone.
- Exact p-values (p = .03) unless below .001; test statistic and df where the venue expects them.
- Every percentage travels with its base N; every table caption states N, or points to
  where it is stated.
- After the numbers, one plain-language magnitude sentence ("roughly one additional
  wrong answer per twenty prompts") — magnitude, not enthusiasm.
- Reserve "significant(ly)" for statistical significance only.
- What each reported analysis must carry, and the arithmetic that ties a printed
  statistic to the numbers beside it, are in `statistical-reporting.md`.

### Tense discipline
Past for what you did and found ("we collected", "replies declined"); present for what the
paper argues and what exhibits show ("Table 2 reports", "this pattern indicates"); present
for standing claims in the literature ("moderators remove more at night").

## 2. Non-native patterns to catch when polishing

When the user drafts in English as a second language, catch these alongside the AI tells,
quietly, without comment unless asked:

- "Besides," / "What's more," / "As we all know" as connectives → "Moreover" is also banned
  (`prose-bans.md` §2); use content-bearing links or none.
- "researches", "informations", "evidences" → mass nouns.
- "the phenomenon of X" → usually just X.
- "more and more" → increasingly, or give the trend's numbers.
- Article errors (a/the) around abstract nouns — check every "the" before a first mention.
- Overlong subject phrases before the verb → front the verb sooner.

## 3. Worked example

**Before (AI-flavored):**
> In recent years, large language models have become increasingly prevalent in the realm of
> public services, playing a crucial role in shaping how users find help. It is worth
> noting that these systems may potentially introduce biases into the advice process.
> In this paper, we delve into the housing advice produced by LLMs, shedding light on
> their error profiles and providing valuable insights for multiple stakeholders.

**After (professional):**
> When a tenant asks a chatbot how long they have to answer an eviction notice, the answer is
> drawn from text that covers some states well and others barely. Which deadlines these
> systems get wrong, and for whom, is currently unmeasured. We audit the
> answers of [N] language models against [N] state statutes, and ask which tenants
> are told the wrong date.

What changed: opens inside the phenomenon, asserts the gap as a fact, names the actual study
design, carries placeholders instead of vagueness, zero banned lexicon, varied sentence length.
