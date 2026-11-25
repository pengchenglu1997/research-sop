# Professional register: bans and AI tells

Job: What never appears in paper prose: lexical bans, boilerplate frames, structural tells, AI-tone signal families and claim-inflation words.

Why this matters: reviewers and editors in 2026 actively pattern-match LLM prose. A single
tell ("delve", a triad chain, a roadmap boilerplate) doesn't just read as lazy — it makes the
reviewer distrust the *science*. The goal is prose that reads like a careful human researcher
on a good day: asserted, specific, rhythmically varied, and exactly as hedged as the evidence.

---

**The boundary this unit does not cross.** The work here is making prose read as careful
human writing, because it should be: the author's own claims, in the author's own
judgment, without the verbal habits that signal an unedited generation. That is editing.
It is not the same as defeating an AI-detection classifier, stripping provenance
watermarks, or laundering generated text past a disclosure requirement, and none of those
is done here whatever tooling exists for them. The user's own rule stands above this unit:
the venue's AI-use policy is fetched and complied with, and the disclosure says what was
actually done. A paper that needs its provenance hidden has a problem this unit cannot
fix.

## 1. Hard lexical bans

Never emit these in paper prose. If revising user text, replace them.

| Banned | Why | Use instead |
|---|---|---|
| delve (into) | #1 LLM tell | examine, analyze, trace |
| landscape, realm, tapestry, journey (metaphorical) | LLM filler metaphors | name the actual thing |
| crucial, pivotal, vital | asserted importance | show the consequence instead |
| underscore, highlight (as discourse verbs) | LLM discourse glue | state the point directly |
| shed light on, offer/provide (valuable) insights | vague deliverable | say what is actually learned |
| foster, garner, bolster, harness, leverage (verb) | corporate-LLM register | promote, receive, support, use |
| multifaceted, holistic, nuanced, comprehensive (self-describing the work) | self-praise | demonstrate, don't assert |
| seamless(ly), robust (outside statistics) | filler | delete or specify |
| notably, importantly, interestingly (sentence-initial) | evaluation without content | delete; let the fact carry it |
| significantly (non-statistical use) | ambiguous with p-values | substantially, or give the magnitude |
| novel, "the first to" | claim requiring proof | only after the SOP term-provenance check, with the search described |
| ever-evolving, rapidly changing, in the age of AI | grandiose framing | delete |
| plays a (crucial) role in, serves as, acts as | verb evasion | use the real verb |

## 2. Boilerplate frames to delete on sight

- "It is worth noting that X" / "It is important to note that X" → "X."
- "In recent years, X has attracted increasing attention" → open with a concrete fact about X.
- "With the rapid development/advent of X" → same.
- "In this section, we will..." / "This section discusses..." → cut; start with the content.
- "The remainder of this paper is organized as follows." → if a roadmap is needed at all, one
  content-bearing sentence ("Section 4 tests whether the effect survives the 2011 window restriction.").
- "Taken together, these bodies of work..." → state the synthesis claim directly.
- "In conclusion / In summary / Overall," → cut; a conclusion doesn't announce itself.
- "not only X but also Y" → usually just "X and Y", or two sentences.
- "By doing X, we Y" (repeated) → vary or invert.
- "Moreover," as a sentence-initial connective → a content-bearing link, or none.
- Endings that widen to grandiosity ("...with implications for society at large",
  "...paving the way for future research") → end on the specific stake.

## 3. Structural tells

These are harder to spot than words and matter more.

- **Rule of three.** LLMs produce triads compulsively — three adjectives, three clauses, three
  examples, three contributions, three implications. Audit every draft: if a page (~500 words)
  has more than ~2 triads, break some into pairs, singles, or fours. A triad whose three items
  each carry distinct content is not a tell; a triad padded to reach three is. On an excerpt,
  judge by that content test, not by the count. Asymmetry reads as human.
- **Uniform rhythm.** Consecutive sentences of near-identical length are a tell. Mix a 35-word
  analytic sentence with an 8-word assertion. Short sentences are allowed. Use them.
- **Meta topic sentences.** "This paragraph discusses the limitations of prior audits" announces;
  "Prior audits measure exposure, not judgment" asserts. Every paragraph opens with a claim,
  not a table of contents.
- **First/Second/Third scaffolding in every paragraph.** Fine in the Introduction's findings
  unit and in an ordinal Limitations block; a tell when every discussion paragraph
  enumerates. Let logic, not numbering, carry order.
- **Always-exactly-three lists** (especially contributions labeled Empirical/Methodological/
  Practical). Real papers have 2 or 4 contributions. Whether they are organized by finding
  or labelled by contribution type follows the venue (venue profile §param
  contribution_labelling). With no profile, do not force a trichotomy, but labelling
  contribution types is allowed.
- **Paragraph mini-summaries.** LLM paragraphs often close by restating their own opening.
  End on the new information, not a recap.
- **Em-dash density.** At most ~1 per paragraph. Same for semicolon chains.
- **Perfectly parallel subsection anatomy.** If every subsection has the same number of
  paragraphs with the same internal shape, vary it.
- **Colon-titled everything.** One colon title per paper is fine; every subsection titled
  "X: Y of Z" is a tell.
- **Bold terms mid-prose** and bullet lists inside running text — venue prose is paragraphs;
  the standard exceptions are the Introduction's displayed RQs and findings unit, and run-in
  labels at paragraph starts (`section-introduction.md`, `section-discussion-conclusion.md`).
- **"This suggests that..." after every result.** Vary: "consistent with", "indicates",
  "implies", "one reading is" — or state the interpretation as a claim.

## 4. Second scan: AI-tone signal families

Some patterns sound machine-written even when every word is ordinary. Treat a match as a prompt to ask whether the phrase informs the reader. It is not an automatic cut.

- **Inflated significance.** "This survey marks a turning point in the study of
  online trust." State what the survey adds: "This survey measures trust in
  sellers before and after a purchase."
- **Trailing participles.** "Replies fell by 12%, highlighting the fragility of
  online debate." End at the number, or defend the inference in a new sentence.
- **Promotional adjectives.** "A rich, powerful corpus of forum posts." Give
  the size, period and source.
- **Unnamed authorities.** "Scholars agree that annotators are biased." Cite
  the studies, or drop the claim.
- **Avoiding plain "is" and "has".** "The panel serves as a sample of sellers
  and boasts four waves." Write "is" and "has".
- **Contrast formulas and false ranges.** "Not merely a platform, but a
  society"; "from memes to democracy". State the positive point, and list the
  actual cases.
- **Renaming one object.** "Users", "participants" and "community members" for
  one sample. Pick one term and repeat it.
- **Stacked hyphen compounds.** "A theory-driven, platform-agnostic,
  human-validated pipeline." Keep the compound that matters, and turn the others
  into clauses.
- **Echoed headings.** "Sampling Strategy", followed by "This section describes
  our sampling strategy." Open with the first sampling decision.
- **Padding and stacked hedges.** "It is worth noting that this may potentially
  suggest." Keep one hedge, and tie it to its cause: "Self-reported use may
  understate exposure."

Cleaned prose can become flat. Bring it back without adding facts. Vary sentence rhythm: follow a long account of sampling with a short result. Use exact detail already in the manuscript, such as the number of coders. State trade-offs honestly: "Hand coding limited us to 2,000 posts but let us resolve sarcasm."

## 5. Claim inflation: soften or flag unless the evidence carries it

Never generate these. When the user's draft contains one, do not silently
keep it and do not silently soften it: in a polish this is a meaning-risk
edit, shown as a before/after pair for the author to decide (decision-rights H3,
D-WORDING); in a draft you
are writing, use the calibrated verb from the verb ladder (`<plugin>/shared/hedge-ladder.md`).

English: these words often claim more than the evidence supports: first / only (without the documented sweep), proves, unprecedented, groundbreaking, revolutionary, definitive, conclusively, undeniable, unquestionably, always, universal, best, optimal, perfect, guarantees, paradigm-shifting, pioneering, flawless.

Chinese (in the user's own drafts): 首次, 唯一, 填补空白, 国际领先, 充分证明, 彻底解决, 颠覆性, 前所未有.

Replace "proves" with "supports" or "is consistent with". Replace "certainly" with the estimate and its interval, "best" with the comparison won, and "unprecedented" with the measured difference. Use "first" only after the SOP term-provenance and scoop checks, bound to the setting.

The aim is a fit between claim and evidence, not weaker claims everywhere. Over-hedging also misreports a result.
A gauntlet-passed result with a stated scope earns "shows",
whether it was planned or found in the data.
