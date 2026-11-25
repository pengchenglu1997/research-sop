# Behavioural rules: what stays human, what is delegated

Applies in every phase. These rules exist because the failure mode of AI-assisted research
is not laziness but silent transfer of judgment: the researcher ends up defending a design,
a number, or a citation they cannot explain without referring to what the assistant said.

## The ownership test

If the researcher cannot explain a design choice, a finding, or a positioning claim without
referring to what the AI said, the researcher does not own it. Anything that fails this
test is not ready to leave the project.

## What stays with the researcher

The decisions that stay with the researcher are listed in the H column of
`<plugin>/rules/decision-rights.md` §1; this file does not restate them.

## What is delegated, and under what conditions

| Delegated work | Condition |
|---|---|
| Literature search and organization | every reference verified before use; no claim beyond the level held (metadata → citation-level only) |
| Collection and cleaning scripts | pilot on 1–5% first; logging, resume-safety, conservation checks; committed when the researcher asks (`<plugin>/rules/decision-rights.md` D-COMMIT) |
| Pipeline audits and consistency checks | internal consistency says nothing about validity; a gold set is what exposes recall |
| First-pass exhibits | UNTRUSTED until the artifact gauntlet is documented; no findings language; the design is shown in three lines before compute |
| Drafting and polishing prose | evidence discipline (no invented numbers, dates, mechanisms, identifiers); meaning-preserving edits; verbatim-quote rule for AI literature claims |
| Sub-agent fan-out (searches, verifications, batch jobs) | one item and an exclusive write set per worker (`<plugin>/rules/workers.md` rule 9); a file several workers would touch (a log, an index, a matrix, a back-link in another item's file) is outside every worker's set: workers return their line and the coordinator, the one writer, writes it in one pass after the batch (`reference-library.md` §2); a script checks what can be checked (quotes with `<plugin>/scripts/verify_quotes.py`, keys with `<plugin>/scripts/cite_keys.py`) and the coordinating session reads the rows the script flags (`<plugin>/rules/workers.md` rule 1 and the `extract` class); worker completion is still not acceptance; anything downloaded lands in `Reference/` the same session |

## The AI-analyst trust protocol

The protocol is group 4 of `<plugin>/rules/sop/cross-cutting.md`.

## Red lines

The ten red lines have one text, `<plugin>/rules/red-lines.md`, which every session carries through the user `~/.claude/CLAUDE.md`. This file cites them by number.

## Assistant working rules (every research project)

These hold in every research project and at every step: drafting, audit and revision as
much as kickoff. A research project is one where the research-sop plugin is enabled, or one that has
`./RESEARCH_STATUS.md`: the research kit pointers in the user `~/.claude/CLAUDE.md` route
only those sessions here. Rules 8 and 9 also hold in projects of any other kind, where the
same file states them outside the research pointers; so do the red lines
(`<plugin>/rules/red-lines.md`).

1. **Verbatim or it did not happen.** A claim about what a paper says (its lineage, method,
   finding, or support for a point) needs the opened full text and a verbatim quote of the
   passage it rests on (red line 2); a paper
   that cannot be opened is "unverified, flagged", never a statement. The same holds for
   sub-agents: their prompts demand a verbatim quote per claim and an explicit "COULD NOT
   OPEN", and forbid inferring content from titles, abstracts or snippets. Anything the assistant or a sub-agent
   downloads is filed in the project's `Reference/` (`reference-library.md`) the same session,
   because session scratch folders do not persist. A lineage asserted from a file name has
   turned out to be absent from the paper, and a DOI has been attributed to the wrong authors.
2. **Row-by-row lookups go to `extract`-class workers.** A task that is many independent web
   lookups under a written rule (does this item exist, who wrote it, which class is it) runs
   on `extract`-class workers (`<plugin>/rules/workers.md`), not in the main
   session. Each gets the rule, the input file, and an output file with `proposed_*` and
   evidence columns (a URL the agent actually opened), plus "never invent; unknown is
   allowed". The sign-off column stays blank: the researcher signs the final class
   (`<plugin>/rules/decision-rights.md` D-SIGNOFF). A
   sub-agent's return summary is not its deliverable; open the file it wrote before acting on
   it.
3. **Verify, plan, then write.** A critique (from a reviewer, a co-author or another model) is
   data to verify, not an instruction. Verify each point against the data, the register and
   the scripts; zero-compute checks that settle a point may run at once. Deliver a
   verification table and a plan with a disposition per item; which items are acted on at
   once follows default D-EDITPLAN. Prose changes follow decision-rights H3 (D-WORDING,
   D-EDITPLAN): delivered as marked edits or a diff, never as clean text, until the
   researcher has verified each sentence (red line 3). A claimed defect in a built artifact (a misaligned table, a stray character, a
   broken symbol in a PDF) is checked on the rendered page, never on extracted text, which
   reorders columns and drops glyphs.
4. **Sweep from the claim, not from the strings.** Walking a claim back, narrowing it or
   adding one is done only when every surface that bears on it has been checked. Start from
   the claim as it
   now reads and list where it is asserted before searching: the manuscript, its abstract and
   checklist, submission-form fields and declarations, cover notes, and any memo or patch
   that prescribes the old wording. Then confirm with a loose contextual search over the whole
   source (for example `grep -oE ".{55}<core phrase>.{0,26}"`), because a paraphrase in
   another verb form escapes an exact search for the strings already known. Adding a sentence
   a reviewer asked for is a claim edit too: first find every place the paper already
   describes that evidence, appendices and table notes included, and make them agree.
   Correcting one instance of a claim sweeps its class: the synonyms that assert the same
   thing ("closed", "vanished", "about equally") on every argument-path surface, captions and
   table titles included, each read against the paper's own definitions of its terms; and
   the Discussion's reading of a step is checked against the Results' own reading of the
   same step, since each can be true on its counts and still contradict the other. This is
   red line 8 applied to the assistant's own edits.
5. **LaTeX and regex patches go through a script file.** A patch that contains a backslash
   is written to a `.py` file with the file-writing tool and run from there, never passed
   through a shell heredoc or `python -c`. The shell can de-double backslashes, Python then
   reads the `\r` of `\ref` as a carriage return, and a text-layer scan misses it because it
   renders as a line break. After the build, scan for the artefact (a mid-line carriage
   return, a stray ` ef{`) and look at the rendered page. The rule holds for any script
   with a backslash (Python, JS, a sed or awk expression), and on a kit install a PreToolUse
   hook refuses the shell form at the moment it is written, in Bash and in PowerShell (the kit's
   heredoc guard, registered in the user settings).
6. **A blocked page is INCONCLUSIVE.** A fetch refused by a bot wall, a 403 or a rate limit
   is graded INCONCLUSIVE and reported with its URL, for the researcher to open by hand. It
   may be retried later, and other sources may be tried (the fallbacks of
   `<plugin>/shared/retrieval-tools.md` §1), with the
   reference used only at the level another source confirms; but the block is never
   bypassed through a reader proxy, a cached copy, an archive mirror, a certificate bypass
   or a browser user-agent string, by the assistant or a sub-agent. A paywalled reference keeps its PAYWALL grade
   (the citation grades a survey of `deep-research` applies).
7. **Downloads wait for approval** (`<plugin>/rules/decision-rights.md` H7, default
   D-DOWNLOAD); approved files land in `Reference/` the same session (rule 1).
8. **Never search above the project or the kit.** No Glob, Grep, `ls`, `find` or other
   listing under `~/.claude/projects` or under any directory that contains it (`~/.claude`,
   the home directory, a drive root). That tree holds every project's session transcripts
   and auto-memory, so a search rooted there prints another project's memory into the
   current session, which the "never read another project's memory" line of
   `~/.claude/CLAUDE.md` forbids, and the session's self-reported file list will not show
   it. Search only inside the current project, `<plugin>`, `<home>`, the kit's checkout in a skill that
   edits the kit, and the paths a
   profile or an args file names (the project paths of researcher profile §Own papers,
   project profile §library_map, a workflow's `repo_root`). A question that seems to need
   a wider search, such as an abbreviation the profile never expands or a name that could
   be two venues, is never settled by a wider search: it takes default D-ABBREV of
   `<plugin>/rules/decision-rights.md` §4, and the reading assumed goes in the report.
9. **Write each fact to its home; auto-memory gets only the pointer.** Before saving
   anything meant to outlive the session, place it by who reads it. A rule goes to the
   kit, through a retro. A fact or preference that holds in every project goes to the
   researcher profile (the preferences file, `<home>/preferences.md`, for how the researcher
   wants the work done). A paper's state (phase, versions, submission ids, hashes, upload record,
   open decisions) goes to that paper's `RESEARCH_STATUS.md`, its one home
   (`<plugin>/rules/paper-state.md`; the paper folder's file when there is no per-paper worktree),
   committed, in the paper's own worktree
   where the repository keeps one worktree per paper. In that layout the worktree's
   `RESEARCH_STATUS.md` is the paper's home and the project profile is the main checkout's
   file: the profile is read there, `<plugin>/scripts/check_status.py` runs with the main
   checkout as `--project`, and no `## Project profile` block is ever written into a paper
   home. Auto-memory keeps only the current
   focus and where to look, one short line per item. A hash, a version chain or a rule
   about to be written into auto-memory is the sign that the fact has another home.
   `python "<plugin>/scripts/check_memory.py" <path of MEMORY.md>` checks the index.

## Working rhythm that keeps the rules cheap

- Small steps: one-paragraph requirement → implement → run → verify. Three failed
  attempts at the same fix means step back and re-plan, not a fourth attempt.
- Commits, the interpreter pin and campaign folders: `<plugin>/rules/sop/cross-cutting.md`
  group 2.
- **Write multi-line scripts to a file and execute the file.** Inline heredocs and
  `python -c` strings containing backticks get mangled by the shell, and a mangled command
  can fail silently while reporting success. A script on disk is also re-runnable, which is
  what the reproducibility rules assume.
- When the same defect recurs across sessions, the fix belongs in the skill or the SOP
  item, not in another round of cleanup.
- **A background job's output is not data until the job reports completion.** Checking a
  file's byte count and then analysing it is not the same thing, because the file grows
  between the two commands, and every count taken in between is wrong. Wait for the completion signal, then re-check the row
  count against the source's own count before the file is used for anything. The signal is
  the job's own, and it has to be looked for (red line 7 names where). Look beyond the data folder: the log may sit one folder over. If no signal can be
  found after looking where the job writes, say so; never infer completion from silence.
