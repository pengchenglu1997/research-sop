# Brief given to each round-two manuscript builder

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
