# Closest prior work (Part B)

Job: The closest works, everywhere and in the venue community, each with the one axis that differs and whether it predicts the headline; group-internal papers; a dataset venue's own collection.

Take several sets of search terms from the idea (phenomenon + setting; mechanism +
outcome; method + data type; for an experimental ML or NLP idea: core method + domain;
mechanism + task; technique + benchmark). Search each group twice: unrestricted, and restricted to the
target venue (adjacent venues are searched in Part C, once they are known; that keeps
Part B to about six calls and inside rate limits). When `~/.claude/library-root` names a
library, read its page for the established result before searching and enter
the papers on it as rows, "Where found" = library (`<plugin>/rules/reference-library.md` §6d); the searches
still run, because the library is a starting map. Report:

| Paper (title, authors, year, venue) | Where found | Same as our idea on | Differs on (the one axis) | Predicts the idea's headline? (yes/no, why) | Evidence level |
|---|---|---|---|---|---|

Rules: 3–5 closest works unrestricted, 3–5 from the venue community (they may overlap);
the "differs on" axis is one of object (the thing acted on), mechanism, setting (the
problem setting), granularity (of the input), data, estimand;
a similar title alone establishes nothing; failing to find even one differing axis is the
F1 signal, and so is a "yes" in the predicts column on a row whose only axis is setting
or data. A differing axis is necessary, not sufficient: every row's axis must pass the
predictability test (`<plugin>/rules/idea-audit.md` F1). A paper by the user's own group or advisor found here is flagged
GROUP-INTERNAL (the user's papers are in researcher profile §Own papers, the group and
advisor in project profile §collaborators and the project's `outputs/group_internal_map.md`
when it has one; a fact no file holds follows `<plugin>/rules/decision-rights.md` §3: an
empty §Own papers is D-OWNPAPERS, an empty §collaborators D-PROFILEFIELD) and
handled in Part D as its own advice item: state the new estimand or object against each
such paper in one sentence, recommend settling the novelty split (agreed in writing,
`<plugin>/rules/literature-protocol.md`) and authorship with the advisor before submission, and check whether any group member is an
editor at the target venue (a conflict to declare, or a reason to reorder the chain).
"Not found" is reported as `<plugin>/rules/novelty-audit.md` says (here: "no directly
overlapping work retrieved under <keywords> on <date>"). Every row meets the evidence rules of `<plugin>/shared/retrieval-tools.md` §2,
and without retrieval the table is not filled from memory: the novelty judgment takes the
label `<plugin>/shared/retrieval-tools.md` §1 gives.

At a dataset venue that hosts its own collection, also search that collection for datasets
that reuse the idea's nearest neighbour; the reuse itself is metadata (the listing, the
essay's own abstract, a column name) and goes into the table above as a row with "Where
found" = the venue's collection (the venue profile's Topic and design bar records how
often its essays tie into the venue's own datasets or tools, and how many inherit one
earlier table). What those datasets had to leave out because of the neighbour's
limits is a content claim: it is written only from the opened essay or data table with a
quote, otherwise as "appears to inherit its limits; confirm" (`<plugin>/shared/retrieval-tools.md` §2). Where it holds, it is the
most concrete demand evidence for the F1 positioning sentence, stronger than a uniqueness
claim.
