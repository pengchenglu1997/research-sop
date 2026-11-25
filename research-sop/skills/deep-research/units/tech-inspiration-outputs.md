# Tech-inspiration mode: classes, outputs and acceptance tests

Job: The worker class per stage, the outputs beyond the run folder, and the acceptance tests.

## 1. The class per stage

Each stage's class is in `<plugin>/rules/workers.json` (`workflows.tech-inspiration`), and
the workflow reads it (`<plugin>/rules/workers.md`). Discovery, verification, gap-fill and
reading are `extract`; selection, synthesis, the report and the overclaim read are `judge`;
an anchor document (`anchor_ranks`) is read by a `judge`-class worker, and a card that will
feed a manuscript claim is re-read by the session. Every quote check is `<plugin>/rules/workers.md` §2's script, run by a `fetch`-class worker; no worker writes its
own quote-check script. Effort, by stage: Discover medium (the prompt states the target
count, so lower effort cannot shorten a list silently) and Gap-fill medium; Verify low; Quote-check
low; the script check of the report low; the overclaim reader high; the other stages as the
`effort` arg sets them. INCONCLUSIVE answers follow `<plugin>/rules/workers.md` rule 5. The delivery note records
the class per stage.

## 2. Outputs beyond the run folder

- **Library.** Approved documents are filed in the project's `Reference/_tech-inspiration/`
  sub-library with `_txt/` beside them, under the naming and log rules of
  `<plugin>/rules/reference-library.md` (`author-year-shorttitle-suffix.pdf`; suffix `techreport`,
  `systemcard`, `modelcard`, `blog`, `talk`, `essay`, `interview`, `arxiv` or the venue; a
  talk's text is its transcript). A download log beside them records URL, final URL, size,
  hash, pages and text characters per file.
- **Inspiration index**, one row per verified item, columns: `id` (the reading-list id),
  `title`, `org`, `date` as the item gives them, `canonical URL` (the publisher's page, not
  the download URL), `verified` (date and how), `text` (the library path, or "not
  downloaded"), `one-line lesson` (the first lesson's practice, marked "from summary" until
  the full text was read), `seen by` (project keys), `cite warnings` (from the card). A
  later scan passes the index path as `already_in_library: 'auto'`, so a verified item is
  not searched again.
- **Project profile** §studies_run_here gains one line: the run folder and date.
- **Amendments** the report proposes for the reusable skills are proposals; each goes
  through the research SOP's retro with a changelog entry (`<plugin>/rules/decision-rights.md`
  H8, D-AMEND), after a coverage check of the synthesis against the cards it claims to rest on.

## 3. Acceptance tests (kept in the kit's test suite)

- A dry run of the example args reproduces every prompt in run order with label, phase,
  schema name, model, effort and prompt size, and calls no agent.
- The script and the example args contain no drive letter, project name, paper key or
  venue name, and no `.slice(` on any agent input.
- A planted shortfall (one reader returning nothing; a synthesizer omitting a rank) makes
  the coverage assertion throw with the missing rank named.
- A planted forbidden token in `searched` or `failed_or_blocked` fails the run.
- A report citation whose id is unknown or whose quote status is NOT_FOUND is listed as
  unsupported.
- The six stream keys in the streams file and in the script agree.

