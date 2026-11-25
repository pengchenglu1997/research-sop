# Title and abstract

Job: The title patterns and the abstract's moves: findings serve one claim, the data-essay variant, status, terms, numbers and length.

## Title

Must answer: which title a searcher would find, and the results would support.
Usable patterns: `[core object] in / through [setting or mechanism]`; `[process] shapes
[outcome] in [system]`; `[pattern] of [phenomenon], [scope]`. Avoid "A study of...",
"Towards...", question titles that the paper does not answer, colon titles whose second
half restates the first, and any unverified "first". A title that states a finding puts the
paper's most contested claim on the skim path. Before choosing one, check it against the
points a panel's reviewers agreed on, and where the claim is contested prefer a frame or
the audited object. At a venue whose profile lists finding-titles as a free variable, this
is a choice, not a ban.

Data papers: at a venue without a profile the fallback is `[what], [coverage], [era]: a
[linked / complete / longitudinal] dataset`; at a calibrated venue measure its titles first
(venue profile §param `title_norms`). "Complete", "linked", "comprehensive" and "first" are
claims and face the same evidence test as an unverified "first": each needs a stated
boundary in the text. Where the venue's titles are bare resource names (§param
`title_norms`: no claim adjective, no colon subtitle, no word "dataset"), the title is `[source]
[record type] ([start]–[end])`, the scope words move into the abstract's first sentence,
and the claim words go to the body where they are argued.

Length and naming: read venue profile §param title_norms (its length range and median,
whether numerals or number words appear, whether titles take two parts joined by a colon
with one naming the object of study, and whether the platform, product or record studied
is named as a proper noun, each with its count; a borderline count is a check). Without
a profile, measure the venue's titles in the calibration study, and the generic patterns
above apply until then. Data-paper titles keep their era where the venue's do (§param
`title_norms`, or the profile's Free variables where the span is one).

---

## Abstract

Written twice: as the spec (at scaffolding, with `[VERIFY]` slots) and revised last (SOP P5 order).
One paragraph, no headings, within venue word limit. Moves: phenomenon+stake (1 sentence) →
gap or question (1) → data+method (1–2, with its one real N) → findings (usually 3–5
sentences, one finding or one finding and its contrast per sentence, each about 30 words
or fewer; the headline with its number, the others with theirs as far as **Numbers** below
allows; never merge findings into one sentence to meet a count) → implication (1), where
the implication sentence names the societal stake as far as the findings reach it.
The phenomenon+stake sentence is plain words: no metaphor, no coined term, no qualifier.
The gap or question sentence is plain too: no metaphor, no coined frame. Qualifiers the
design needs go to the body (`readability.md`).

**Findings serve one claim.** The failure here is a running account: every move is present
and the findings follow in the order they were tested. Tell the reader what the findings
amount to, in a sentence before them or a meaning sentence closing each step. Keep only
findings whose roster job (`<plugin>/rules/spine-and-logic-chain.md` §0) serves that claim; the rest go to
the Introduction's findings unit (`section-introduction.md`, move 6). Each findings sentence shows what it does to the claim
(rules out a rival, shows the mechanism, bounds the claim) through a link that carries
meaning; order words need an announced set. Test: swap two findings sentences. If nothing
is lost, they are a list. If the findings cannot serve one claim, no rewording fixes it:
take the construct to the author first (`delivery.md`, "When the problem is deeper than
language").

**Data-essay variant.** Where the venue profile's §param `abstract_moves` reads "contents"
(with its count there), the abstract is one or two sentences with the dataset as subject and a
contents verb, naming the unit of record, the coverage span, the size and, where useful,
the source. It carries no stake, finding, method, validation figure or caveat; those open
Significance and Collection. The five-move findings abstract above and the stake clause
SKILL.md rule 9 asks of the abstract do not apply there (rule 9's data-essay mapping;
Precedence: a calibrated norm outranks a generic template); the stake opens Significance
and Context and is reached in Ethical Considerations or Versioning.

**Status and apparatus stay out.** Once the findings begin, no sentence is spent on design
status. The abstract carries no thresholds, intervals, counting rules or failure-rate
bookkeeping, and spends no sentence or clause stating the design's confirmatory or
exploratory status. It carries few short scope phrases, within venue profile §param
abstract_scope_cap, each attached to the
sentence it bounds; the one boundary `<plugin>/rules/writing.md` §2 allows counts as one of them. A finding
found in the data rather than planned carries no label here either
(`<plugin>/rules/insight-card.md`); a scope phrase bounds
what the design reached (a model set, a sample), never when an analysis was run. "Preregistered" may
appear once, only when an external registration exists; an internal freeze is never
called preregistered. (A preregistered calibration paper may leave the word out of its
abstract, as the profile's Topic and design bar, Not required, records where it does, so
even that word is a judgment.)

**Terms.** Spell out every acronym, and gloss each field term by apposition or example.
The paper's own coined constructs appear only if a phrase in the abstract defines them;
otherwise they wait for the Introduction. A gloss quotes the design's actual strings
exactly and must not collide with another statement in the design: a gloss of one
condition that borrows another condition's actual wording makes the two read as one.
Few terms of art, within venue profile §param term_budget (`<plugin>/rules/writing.md` §2, term budget).
Condition and variable labels count as terms: each name a reader must carry past its
sentence costs one.

A collision of that kind, invented here: in a two-condition design whose statements read
"is listed" and "was listed", glossing the first as "was listed" makes the two conditions
read as one.

**Numbers.** A findings abstract carries few digit-numbers per sentence, counted as the
abstract's digit-numbers divided by its sentences (venue profile §param
`abstract_numbers_per_sentence_max`; graded as `review-readability-tests.md` grades it, and where it
reads "not measured", counted and reported only); a contents abstract keeps
its span and size (Data-essay variant). It keeps the one headline magnitude the one-pass
recall test needs, with its scale in words; where the venue's figure binds, the other
findings carry their direction in words. The method sentence keeps its one real N; frame
sizes and secondary Ns move to the Introduction or Methods, and per-model values to the
Results exhibits (`section-results.md`, item 2). Spelled numbers and counts of units load the reader
too: "Number load" (`<plugin>/rules/writing.md` §2).

**Length.** The house drafting target is tighter than the venue maximum, the longest
calibration abstract (venue profile §param abstract_words, whose value gives the range
and median and whose source column records any house target; without one, draft below
the maximum), with a mean sentence no
longer than the calibration abstracts' (the profile's Norms, Title and abstract), and no
sentence over 40 words beyond the venue's allowance (venue profile §param
abstract_over40_max).

The abstract is the first of the three sections in which the argument must close, and it is
the only one some readers will ever see. Every move above therefore carries content, not a
promise: the gap is stated as a fact about the literature rather than "little is known";
the method sentence names the design and the real N; the findings sentences carry
direction, and the headline its magnitude. An abstract whose findings sentence says "we present results on
the relationship between posting delays and replies" has delivered nothing, and a reader who
stops there has learned only the topic.
Bans: "This paper explores/delves", "valuable insights", "sheds light", opening with "In
recent years". The headline finding carries its actual number and the others at least
their direction, or, for a qualitative finding, its theme with its prevalence or scope
(`placement-map.md`, "Findings by paradigm"); an abstract without them reads as a proposal, not a paper.
