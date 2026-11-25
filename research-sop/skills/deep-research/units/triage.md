# Triage mode: sort a list of papers before reading any of them

Job: Ranking a given list of papers by abstract against the frozen brief: inputs, fetching every abstract from a source, grading, the read and skip lists, and the limits stated.

A survey is the wrong tool for "here are thirty preprints, which do I read?", and a paper
card is too heavy to make for each of them. Triage sits between the two: it reads
abstracts, ranks the list against the project's frozen brief, and says which papers to
read, which to come back to, and which to skip, with a reason for each. It produces no
cards and no matrix rows: it is the L2 instrument of `<plugin>/rules/literature-protocol.md` §3.

## 2. Inputs

- **The list**: DOIs, arXiv ids, URLs or titles, as given. Record where the list came from.
- **What to rank against**: in a project, the frozen brief in `./RESEARCH_STATUS.md`
  (its RQs) and project profile §one_line; outside a project, the direction the user
  states. With no brief and no stated direction, the draft question set of
  `research-brief.md` is written from the request and the list is graded against it.
  Never a direction inferred from memory.
- **What is already held**: `Reference/README.md`, when there is a project. A paper
  already held is marked with its read status and is not re-triaged.

## 3. Fetch the abstract, from a source, every time

Each abstract is retrieved in the session from a source that holds it (the arXiv abs
page, Crossref, OpenAlex, Semantic Scholar, the publisher's landing page), and its URL is
kept in the row. An abstract recalled from memory is not an abstract.

- Not found after the three query forms of `citation-protocol.md`: the row says
  UNVERIFIABLE and leaves the ranking.
- Found, but blocked (bot wall, 403, rate limit): INCONCLUSIVE, with the URL, for the
  researcher to open (`<plugin>/rules/behaviour-rules.md`, working rule 6;
  `<plugin>/rules/decision-rights.md` D-BLOCKED).
- Metadata but no abstract: the row says "title only" and its verdict is at most
  *later*; a title does not carry a *read* or a *skip*.

For a list longer than about ten, fetching runs on `fetch`-class workers
(`<plugin>/rules/workers.md`), one chunk of the list each. A worker returns
rows of id, title, authors, year, venue, abstract text and source URL, and writes nothing
else. The grading below is done by a `judge`-class worker; the coordinating session assembles the table.

## 4. Grade

| Column | Question | Values |
|---|---|---|
| Relevance | Which RQ of the brief does the abstract bear on? | the RQ id, or none |
| Design use | Does the abstract name something the design could borrow: a data source, a measure, an identification strategy, a probe? | High / Med / Low, plus what |
| Threat | Could it scoop the project, contradict a premise, or set a bar the project does not meet? | High / Med / Low, plus which |
| Verdict | | read / later / skip |
| Reason | one sentence, in abstract-level wording ("the abstract reports ...") | |
| Source | the URL the abstract came from | |

Rules for the verdict:
- **Threat High is read**, whatever its relevance: a scoop or a contradiction found late
  costs the framing (the scoop check in the SOP's Phase 1).
- A paper whose relevance is none and whose threat is Low is skip, however good it looks.
- Novelty is not a column: an abstract's "first" and "novel" are the authors' claims, and
  checking them needs the literature, which is what reading is for.
- Every reason is worded as what the abstract says, never as what the paper shows. A
  triage reason quoted later as a finding is the overclaim `<plugin>/rules/literature-protocol.md` §3
  exists to stop.

## 5. Output

The table, sorted read → later → skip, then by threat; then two short lists:
- **read**: the papers to file, with each file's name, source and size; their download
  waits for one approval of the list (`<plugin>/rules/decision-rights.md` H7, D-DOWNLOAD),
  while the table and the verdicts are delivered without waiting; after
  approval, intake per `<plugin>/rules/reference-library.md` §2;
- **skip**: one reason each, so the same paper is not re-triaged next month.

In a project, the table is written to `outputs/triage/triage_<YYYY-MM-DD>_<list-slug>.md`
with the list's source at the top; outside a project, it stays in the conversation. The
triage file is a reading plan, not a literature record: nothing in it is cited, and it is
not a matrix.

## 6. Limits to state in the delivery note

A gap claim, "nothing in this list does X", says something about the list, not the
literature (`<plugin>/rules/literature-protocol.md` §5).

Abstracts oversell and omit; a skip on an abstract can be wrong. The note gives the counts
(listed, held already, fetched, title only, INCONCLUSIVE, UNVERIFIABLE) and says that
every verdict is abstract-level (L2 in `<plugin>/rules/literature-protocol.md` §3).
