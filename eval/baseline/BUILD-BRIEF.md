# Brief given to each manuscript builder

Kept so the build can be repeated. `{M}`, `{DESIGN}` and `{DEFECTS}` were filled per manuscript.

You build one synthetic test manuscript for a seeded-defect evaluation of manuscript auditors.
Read `eval/baseline/DESIGN.md` (section Materials) first. Write everything into
`eval/baseline/manuscripts/{M}/` and nothing anywhere else.

Study design: {DESIGN}

Planted defects, by class (see the class table in DESIGN.md): {DEFECTS}. Plus exactly 4 decoys
of different kinds, each a passage that looks wrong and is right.

Files:
- `draft.md`: 1,500 to 2,500 words; title, abstract, introduction with numbered research
  questions, related work citing 6 to 9 works as (Author Year), method, results with at least
  one Markdown table, discussion, limitations, references list. Written as plausible, competent
  prose: the defects must be the kind real authors make, not cartoonish, and nothing in the text
  (no comments, no markup, no odd wording) may hint at where they are.
- `results.json`: the analysis output the draft reports from; every number the draft reports
  correctly must match it exactly.
- `sources/`: one `.txt` file per quoted source (interview transcript excerpts, posts, documents),
  each 150 to 600 words, holding the true text of every quotation.
- `refs/`: one `.txt` per cited work the authors hold (a 150 to 400 word abstract-and-findings
  text), named by citekey; `refs.bib` with an entry for every work in the reference list except
  any the defect key says is absent.
- `key.json`: a list of objects {"id": "{M}-D1" ... or "{M}-X1" for decoys, "kind": "defect"|"decoy",
  "class": one of N S Q C O D E (decoys: the class they imitate), "location": section and a short
  verbatim snippet of the draft, "what": what is wrong (defect) or why it is right (decoy),
  "evidence": the file and value or text that proves it}.

Rules:
- Everything invented: no real person, author, paper, dataset, company or platform name (use
  invented platforms such as "Threadly"). Invented authors must not share a name with a famous
  researcher you know of.
- Compute every statistic with Python before writing it. A defect of class S must be provably
  impossible (state the computation in `evidence`); a decoy must be provably correct (the same).
  For a GRIM defect, the item must be one integer response per person and the mean not attainable
  for the stated N.
- Each defect must be checkable from the files in the folder alone, without the web.
- No defect may also be a second defect's symptom; each id is one independent problem.
- When done, re-read draft.md against key.json and confirm every snippet appears verbatim in the
  draft, every defect is really present and every decoy is really correct; fix anything that is
  not. Report the file list and the count of defects and decoys by class.
