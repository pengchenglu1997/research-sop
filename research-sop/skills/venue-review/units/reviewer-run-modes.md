# Reviewer run modes: headless or in-session

Job: Why a sub-agent prompt is not the whole context, the headless run through isolated_run.py with its probe, canaries and exit codes, the in-session fallback and its interim line.

**The leak.** A sub-agent spawned from a project session is not a fresh context. The
harness gives every sub-agent the project's context (`<plugin>/rules/workers.md` rule 4), so a reviewer
spawned from inside the project already holds what hard rule 1 keeps out of the prompt: the
paper's versions and submission history, the earlier panel verdicts, the known weaknesses.
Keeping the AC's sources out of the prompt closes the prompt, not the harness.
Independence is delivered by the run mode, and the record states which one ran.

**Run modes.** Choose one and write it at the head of the slate line (`slate-design.md` §3, `panel-record.md`).

- **headless** — delivers independence. Each reviewer is its own `claude -p` process,
  started from a temporary directory outside every project **and outside the home
  directory**, with the prompt below on stdin and everything it needs inline: packet,
  guidelines, calibration texts, the section table, and for the domain reviewer the
  established result the AC retrieved (`stances-and-charges.md` §2, domain
  charge). `--tools ""` removes every tool, so
  the reviewer cannot open a profile even when a global instruction tells it to;
  `--setting-sources project` loads neither the user `~/.claude/CLAUDE.md` nor user skills,
  plugins or settings, and works with a subscription login (`--bare` does the same but
  needs an API key). The home-directory condition is not optional: a folder under `~`
  inherits `~/.claude` as its project `.claude`, so the session sees the user CLAUDE.md
  and every user skill despite `--setting-sources project` (kit pilots; on
  Windows the system temp folder is under the home directory, so use a folder on another
  drive or beside the kit). The class's model (`<plugin>/rules/workers.md`) must be one the
  installed CLI supports: an
  old CLI refuses a newer model with `400 ... does not support this model`, and then
  `claude update` comes before the panel, never a silent fall back to the CLI default.
  Write the model the JSON result reports (the keys of its `modelUsage`) into the slate
  line, not the name requested.
  Flags as printed by `claude --help` on 2026-10-12; that output is the authority when a
  flag is refused.

  The script `<plugin>/scripts/isolated_run.py` carries out this run
  mode (`<plugin>/rules/external-systems.md` X-CLI). The novelty audit's blind filing uses the same script. Run it from the AC's
  session with its shell tool. The prompt files must sit outside the panel folder:

  ```
  python "<plugin>/scripts/isolated_run.py" reviewer-1.txt reviewer-2.txt reviewer-3.txt \
      --out <panel folder> --canary <string> --canary <string>
  ```

  The script does the following:
  - **Picks a folder.** On Windows the default is `_isolated_runs/` at the root of the
    kit's drive. It refuses any folder that is under the home directory, inside a git
    repository, or below a CLAUDE.md or `.claude` folder.
  - **Probes first.** It sends the probe ("were you given any user-level CLAUDE.md…")
    with the same flags and stops unless the answer is no.
  - **Runs the reviewers in parallel.** It reads every output as UTF-8, because a platform
    default such as cp1252 fails on the first non-ASCII character. It writes each review
    as soon as that run ends.
  - **Reports failures.** A non-zero exit, a result that does not parse, `is_error` or a
    timeout marks that run as failed. A timeout kills the whole process tree, so a hung
    reviewer is reported rather than waited out.
  - **Reports the model** from `modelUsage`.
  - **Checks canaries.** At least one `--canary` is required: the canaries are chosen as
    for every headless job (`<plugin>/rules/novelty-audit.md` §2, run mode), such as a version
    tag or an internal name.

  **Exit codes:**
  - 3: a canary hit; the reviews are void;
  - 5: the probe errored, for example the model was refused or the login has expired; run
    `claude update`, or log in, before the panel;
  - 4: the probe did not answer no;
  - 2: a bad argument or base folder;
  - 6: there is no `claude` binary;
  - 1: a reviewer's run failed.

  On 2, 4 or 5, fix the cause and rerun; when the cause cannot
  be fixed in the session (a login only the researcher can renew), the panel runs
  in-session under D-HEADLESS (`<plugin>/rules/decision-rights.md`), labelled, and the
  report lists it under "Decided without you".

  The AC reads the reviews (`<panel folder>/reviewer-<n>.md`) only after every run has
  returned.
- **in-session** — does not deliver independence. Sub-agents of the AC's session, in
  parallel; use it only when headless is unavailable (no `claude` binary, no shell tool;
  D-HEADLESS).
  The slate line reads `in-session reviewers, memory inherited`, the record carries the
  interim line below, and the AC discounts agreement (`<plugin>/shared/meta-review.md` §1 item 2). No harness setting that
  suppresses memory and CLAUDE.md for sub-agents was known when this was written; a run
  under such a setting counts as headless and says so.

**Interim line for in-session runs**, verbatim, directly under the slate line:

```
Run mode: in-session reviewers, memory inherited. Independence not delivered: each
reviewer was spawned from the project session and received its CLAUDE.md and auto-memory.
Agreement between reviewers, and agreement with the project's own audit or gate records,
is discounted in the meta-review.
```

In either mode the prompt carries none of the AC's context sources: no researcher or
project profile, no own-papers list, no repository path. It also carries a disclosure
instruction, so an inherited fact at least becomes visible in the record; disclosure is
not independence.
