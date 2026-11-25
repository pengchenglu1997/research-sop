# Paper state: one home, copies only at events

The one statement of where a paper's state lives and when its copies change.
`<plugin>/scripts/check_status.py` checks it.

- **The home.** Each paper's state lives in one file.
  - In a repository that keeps one worktree per paper, the home is that worktree's
    `RESEARCH_STATUS.md`. Otherwise it is the paper folder's `RESEARCH_STATUS.md`.
  - The home holds the paper's state: phase, versions, submission ids, hashes, the upload
    record, open decisions and its records' paths. It points to the main checkout's file
    for the project profile.
  - **The home is committed** on its branch. An untracked file in a worktree is lost when
    the worktree is cleaned up.
- **The status line.** Directly under its title, the home carries one line in a fixed
  form:

  `Status: <word> <YYYY-MM-DD>; venue <venue and year, or none>; next <event> <YYYY-MM-DD, or none>`

  `<word>` is one of: `idea`, `drafting`, `submitted`, `under-review`, `revise`,
  `accepted`, `rejected`, `desk-rejected`, `withdrawn`, `shelved`, `published`.
- **The project profile's entry.** Project profile §papers holds one line per paper:

  `- <key> — <working title> — <venue> — <status word> <YYYY-MM-DD> — home <path>`

  The home path is relative to the project root; a worktree's home is written
  `.claude/worktrees/<name>/RESEARCH_STATUS.md`.
- **The copies.** Four places may repeat the status. Each copy is written at the same
  event as the home (a submission, a decision or a withdrawal), never on its own. Each
  copy **opens** with the status word and, where it carries one, the date. Anything after
  the opening is free text, and the check never reads it:
  - researcher profile §Own papers: the Status cell. The Venue cell names the same venue
    as the home;
  - project profile §papers: the entry for the paper;
  - the venue profile's History row: at a decision. The row names the paper by its key,
    and its Outcome cell opens with the decision word;
  - auto-memory: the paper's pointer line, whose link text names the key. After the
    dash, the line opens with the word and may carry the date, and nothing more about the
    paper's state (`<plugin>/rules/behaviour-rules.md` rule 9;
    `<plugin>/scripts/check_memory.py`).

  The check accepts the usual spellings of each word at the opening ("under review",
  "in prep", "R&R" and the like; the list is in `check_status.py`). `submitted` and
  `under-review` count as one state.
- **The drift check.** `check_status.py` compares every copy with the home, and
  `/research-sop:next` runs it when it reconciles; the decision-triage record
  (invoke `is-academic-writer`, its Decision letter row) updates every copy the day a decision arrives.
