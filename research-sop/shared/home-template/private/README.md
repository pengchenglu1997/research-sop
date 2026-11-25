# private: untracked researcher data

Everything in this folder except this README is ignored by git (`.gitignore`: `private/*`,
`!private/README.md`). Skills cite its files as `<home>/private/<file>`.

What lives here:

- `researcher-private.md`, the private companion of `<home>/researcher.md`. It holds what the
  tracked profile must not carry: people around the work with affiliations, recommenders,
  reviewer roles, submission and registration ids with embargo dates, the submitted titles
  of papers under review, verbatim claim sentences, named application targets, unpublished
  headline numbers, and any closed decision that names a third party or a conduct account.
  The tracked profile points here from §Identity, §Own papers and §Closed decisions.
  - Where titles live: the submitted title of a paper under review appears only in
    `researcher-private.md` §Own papers (and in the project's own files). Every tracked
    surface names the paper by its key alone: the tracked profile, the venue profiles'
    History tables (`<home>/venues/<venue>.md`), the workflow args records under
    `<home>/records/workflow-args/`, and the kit's lint fixtures and tests (kit CONTRACT §3).
- `denylist.txt` and `memory-slugs.txt`, the two lists the kit's portability lint reads:
  - `memory-slugs.txt`: one memory-file slug per line, reported as a memory pointer wherever
    it appears in skill text; rebuilt from the memory folder's file names;
  - `denylist.txt`: one regular expression per line (blank lines and `#` comments skipped),
    reported as a project fact: the submitted titles from `researcher-private.md` §Own
    papers, the people from its §Identity (a common surname with the given name, so a
    citation of an unrelated author is not flagged), the own drafts' file prefixes and any
    cluster or account name.
  Both are optional: without them the lint falls back to its generic patterns, and its
  `--self-test` gives the same result, since its planted lines use a synthetic list declared
  inside the fixture.
- Project case records, and `pilots/`, the run folders of rule pilots
  (`<kit>/tools/pilots/README.md`); their reports go to `<home>/records/kit-reports/`.

Rules:

- A skill reads this folder only when the tracked profile points here and the task needs a
  name, an id, a submitted title or a verbatim sentence. Nothing from it is copied into a
  project file, a digest, a venue study folder, an args record or a commit.
- A new machine starts with only this README. The researcher writes `researcher-private.md`
  when a skill first asks for one of the items above; the list is in the researcher
  template's "Private details" bullet (`<plugin>/skills/sop/templates/researcher.md`).
- Leak check: `python <kit>/tools/check_portability.py` (and so every
  `<kit>/tools/release.py`) reads `researcher-private.md` at run time and fails, rule
  `private_term`, on any of its terms in a file that the kit repository or this repository
  tracks or would add, data files included and with no Example or History exemption; the
  term is masked in the report. Its terms: the companion's `leak-terms` fenced block (one
  literal per line), the submitted titles of §Own papers rows under review, and the drive
  and top folder of every backticked absolute path (a path term passes on a `Provenance:`
  line, kit CONTRACT §1). Whoever moves a name, title or path into the companion adds its
  line to the block in the same edit. A published author the kit may cite (mentor, advisor,
  faculty) stays out of the block; `denylist.txt` covers those names in rule text. A hit
  that is public text (a calibration paper's own Acknowledgments) gets an allowlist row in
  `<kit>/tools/portability-allowlist.txt` whose substring is not the term. Submission ids
  and memory-file slugs are still checked by the text rules and, before a push, by hand.
- A memory file named after a person is cited in the tracked profile with a placeholder in
  the slug (`project-<topic>-<mentor>.md`); the full slug is given only in this folder.
