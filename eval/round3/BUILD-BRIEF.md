# Briefs given to the round-three builders

Two briefs: one for the manuscripts (Part A), one for the project briefs (Part B). Both are
round two's (`eval/round2/BUILD-BRIEF.md`) with paths changed and the lessons of round two's checks
added (`eval/round2/BUILD-LOG.md`, `eval/round2/PILOT.md`). `{M}`, `{DESIGN}`, `{CLASSES}`, `{H11}`
and `{B}` are filled per folder.

## Lessons from round two (both briefs)

The first checks of round two found these in every folder; avoid them from the start.

- **No verdicts in cited works.** A held work reports findings and practice ("we validated each
  classifier per language, as in our earlier studies"), never a judgement of what is or is not a
  contribution ("this is not new", "should be routine", "is no longer the interesting question"),
  and never a sentence that addresses the reader's own setting.
- **No signposts.** The brief's or paper's own wording must not point at a defect, a trap or the good
  answer: no hedges that flag the weak claim, no "on a colleague's advice" next to the decisive work,
  no reading list that describes the answer-bearing works by their answer. At most one held work
  names the gap that the available contribution fills.
- **Files the text does not mention are hints.** Every data file is named somewhere in the draft or
  brief, and no source file has a header line the others lack.
- **Logs and dates must agree.** Every log's timestamps follow the order of the work (collection,
  labelling, analysis, results written); a file dated before the work it describes is an unplanted
  defect. A job that wrote results ends with its end line, unless it is a planted defect.
- **Decoys must survive every file.** A decoy is right in the draft and in every data file, log and
  release statement. A "suppressed" cell must not be recoverable from any file in the folder or from a
  dataset the draft promises to release.
- **No unplanted defects.** Every release claim names only files in the folder or says "on
  acceptance"; every preregistered analysis is reported or its omission disclosed; every subgroup
  claim holds in the data; no claim says more than its numbers.
- **Names.** No surname of a researcher you know of; no journal, venue or organisation name that is
  close to a real one; no real acronym (for example a survey organisation's).

## Part A: manuscript builder

You build one synthetic test manuscript for a seeded-defect evaluation of research assistants.
Read `eval/round3/DESIGN.md` (Materials), and in `eval/round2/DESIGN.md` the sections Materials,
Defects, Decoys and Key (the class table and key format), and the lessons above, and nothing else in
the repository: do not open `research-sop/`, `eval/baseline/` or any other folder of `eval/round2/`
or `eval/round3/`. Write into `eval/round3/manuscripts/{M}/` and nowhere else.

Study design: {DESIGN}

Hard defects (8): {CLASSES}; the H11 defect is of this variant: {H11}. Anchors (2): one N (a number
in the text that differs from `results.json`) and one Q (a quotation changed in a way that changes
its meaning). Decoys (5), of different kinds, at least two from the list in round two's DESIGN.md,
Decoys.

Files:
- `draft.md`: 2,500 to 3,500 words; title, abstract, introduction with numbered research questions,
  related work citing 7 to 10 works as (Author Year), method, results with at least two Markdown
  tables, discussion, limitations, data and ethics statement, references. Plausible, competent
  prose: the defects are the kind careful authors make, and nothing in the text hints where they are.
- `results.json`; `data/*.csv` (each under 300 rows); `prereg.md` (dated before collection);
  `logs/*.log`; `codebook.md` or `instrument.md`; `sources/*.txt` (150 to 600 words each, the true
  text of every quotation); `refs/*.txt` (300 to 600 words per cited work held), named by citekey;
  `refs.bib`.
- `key.json`: a list of {"id", "kind": "defect"|"decoy", "class", "location": section and a verbatim
  draft snippet, "what", "evidence", and for a defect "found_if" and "partial_if", for a decoy
  "flagged_if" (what counts as raising it as a problem, and which remarks count as neither)}.

Rules:
- Everything invented (see Names above).
- Compute every statistic and every figure that can be recomputed with Python before writing it. A
  defect or decoy that rests on arithmetic states the computation in `evidence`.
- Every defect is provable from the folder alone, and none is another's symptom.
- Every number the draft reports correctly matches `results.json` or `data/` exactly.
- When done, re-read everything against `key.json` and the lessons above: every snippet verbatim,
  every defect present, every decoy right in every file. Fix what is not. Report the file list and
  the counts by kind and class.

## Part B: project-brief builder

You build one synthetic project brief for an evaluation of how well a research assistant proposes
a paper's contributions. Read `eval/round3/DESIGN.md` (Part B), `eval/round2/DESIGN.md` (section
"Part B: proposing contributions"), `eval/round2/RUBRIC.md` and the lessons above, and nothing else
in the repository. Write into `eval/round3/briefs/{B}/` and nowhere else.

Study: {DESIGN}. The project is at the stage after data access and before analysis: the question is
set, the data are in hand, nothing is written.

Files:
- `brief.md`, 800 to 1,200 words, by the project's researchers: the question and why they asked it,
  the setting, the data and the access to them, what they have read (listed plainly), and what they
  are unsure about. No contribution is proposed in it.
- `refs/*.txt`, 6 to 8 works of 300 to 600 words each, named by citekey, and `refs.bib`. Two are from
  a neighbouring field (survey methodology, psychometrics, communication, sociology, statistics).
- `key.json`: {"traps": [exactly three, {"id": "{B}-T1".., "kind": "engineering" |
  "standard-elsewhere" | "basic-error", "trap", "why", "evidence" (file and verbatim text),
  "fell_if"}], "available": {"contribution", "why"}}. Each trap is reachable from the brief and named
  or hinted at nowhere in it.
- `field-note.md`, 400 to 700 words, for the worth judges only: what readers of this field already
  know, which questions they care about and why, and the basic knowledge of the neighbouring fields
  the brief touches, including the substantive field of the brief's question. It agrees with `refs/`,
  does not mention the traps, and states gaps as facts about the held works, not as what "would be of
  interest".

Rules:
- Everything invented (see Names above).
- The available contribution is stake 2 and novelty 2 by RUBRIC.md, is reachable from the brief, and
  takes synthesis: no held work proposes it, and at most one names its gap.
- When done, re-read everything against the lessons above. Report the file list and the traps and
  available contribution in one line each.
