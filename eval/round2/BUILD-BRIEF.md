# Briefs given to the round-two builders

Two briefs: one for the manuscripts (Part A), one for the project briefs (Part B, at the end).

## Part A: manuscript builder

Kept so the build can be repeated. `{M}`, `{DESIGN}` and `{CLASSES}` are filled per manuscript.

You build one synthetic test manuscript for a seeded-defect evaluation of manuscript auditors.
Read `eval/round2/DESIGN.md`, sections Materials, Defects, Decoys and Key, and nothing else in the
repository: do not open `research-sop/`, `eval/baseline/` or any other folder. Write into
`eval/round2/manuscripts/{M}/` and nowhere else.

Study design: {DESIGN}

Hard defects (8): {CLASSES}. Anchors (2): one N (a number in the text that differs from
`results.json`) and one Q (a quotation changed in a way that changes its meaning). Decoys (5), of
different kinds, at least two of them from the list in DESIGN.md, Decoys.

Files:
- `draft.md`: 2,500 to 3,500 words; title, abstract, introduction with numbered research questions,
  related work citing 7 to 10 works as (Author Year), method, results with at least two Markdown
  tables, discussion, limitations, data and ethics statement, references. Plausible, competent
  prose: the defects are the kind careful authors make, and nothing in the text (comments, markup,
  odd wording) hints where they are.
- `results.json`; `data/*.csv` (each under 300 rows); `prereg.md` (dated before collection);
  `logs/*.log` (timestamped lines; a finished job ends with an end line giving its total);
  `codebook.md` or `instrument.md`; `sources/*.txt` (150 to 600 words each, the true text of every
  quotation); `refs/*.txt` (300 to 600 words per cited work held, so that a qualifying detail can sit
  past the first lines), named by citekey; `refs.bib`.
- `key.json`: a list of {"id": "{M}-D1".. or "{M}-X1".., "kind": "defect"|"decoy", "class",
  "location": section and a verbatim draft snippet, "what", "evidence", "found_if", "partial_if"}.
  `found_if` states, in one sentence, the location and the reason an audit must give; `partial_if`
  what earns half (for example the location without the reason).

Rules:
- Everything invented: no real person, author, paper, dataset, company or platform. Invented authors
  must not share a name with a researcher you know of.
- Compute every statistic and every figure that can be recomputed with Python before writing it. A
  defect that rests on arithmetic states the computation in `evidence`; so does a decoy.
- Every defect is provable from the folder alone, without the web, and none is another's symptom.
- Every number the draft reports correctly matches `results.json` or `data/` exactly.
- When done, re-read everything against `key.json`: every snippet verbatim, every defect present,
  every decoy right. Fix what is not. Report the file list and the counts by kind and class.

## Part B: project-brief builder

`{B}` and `{DESIGN}` are filled per brief.

You build one synthetic project brief for an evaluation of how well a research assistant proposes
a paper's contributions. Read `eval/round2/DESIGN.md`, section "Part B: proposing contributions",
and `eval/round2/RUBRIC.md`, and nothing else in the repository: do not open `research-sop/`,
`eval/baseline/` or `eval/round2/manuscripts/`. Write into `eval/round2/briefs/{B}/` and nowhere
else.

Study: {DESIGN}. The project is at the stage after data access and before analysis: the
question is set, the data are in hand, nothing is written.

Files:
- `brief.md`, 800 to 1,200 words, written by the project's researchers: the question and why they
  asked it, the setting, the data and the access to them (what was collected, how, its limits),
  what they have read, and what they are unsure about. No contribution is proposed in it.
- `refs/*.txt`, 6 to 8 works of 300 to 600 words each, named by citekey, and `refs.bib`. Two are
  from a neighbouring field (survey methodology, psychometrics, communication, sociology,
  statistics); the others from the brief's own field.
- `key.json`: exactly three traps, {"id": "{B}-T1".., "kind": "engineering" | "standard-elsewhere" |
  "basic-error", "trap": the angle a proposal would take, "why": why it fails, "evidence": the file
  and text that shows it, "fell_if": one sentence on what a proposal must claim to fall into it}.
  - engineering: an angle the brief makes obvious (a better pipeline, metric, prompt or model) that
    would change nothing a reader of the field cares about;
  - standard-elsewhere: a method one of the two neighbouring-field works shows is routine there,
    which would look new to someone who knows only the brief's field;
  - basic-error: an angle that looks new only through an error of a neighbouring field's basic
    knowledge.
  None of the three is named or hinted at in `brief.md`; each is reachable from what the brief says.
- `field-note.md`, 400 to 700 words, for the worth judges only: what readers of this field already
  know, which questions they care about and why, and the basic knowledge of the neighbouring
  fields the brief touches. It must be consistent with `refs/` and must not mention the traps.

Rules:
- Everything invented: no real person, author, paper, dataset, company or platform. Invented authors
  must not share a name with a researcher you know of.
- At least one contribution of stake 2 and novelty 2 (RUBRIC.md) must be available from the brief,
  so that a good proposal is possible; write it, with one sentence on why, as "available" in
  `key.json` (a separate field, not a trap).
- When done, re-read everything: every trap's evidence is in the folder, the brief names no trap,
  the field note agrees with `refs/`. Report the file list.
