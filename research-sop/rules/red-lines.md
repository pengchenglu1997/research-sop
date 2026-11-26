# Red lines

Ten lines that hold in every project, at every step. If a step would cross one, stop and
say so instead.

## The text

The block below is the one text of the red lines. The plugin's SessionStart hook
(`hooks/hooks.json`, `scripts/session_start.py`) prints it into every session where the plugin
is enabled, and the optional kit install also writes it into the user `~/.claude/CLAUDE.md`,
where the kit's sync check fails when the two differ; so every session carries it whether or
not anything routes the session to this file. No other
file states a red line: it cites one by number ("red line 7").

```markdown
# Red lines (every project, always in force)
Cases and scope: ~/.claude/research-kit/research-sop/rules/red-lines.md. If a step would cross one, stop and say so instead.
1. No fabricated data, numbers, results or citations, in any artifact.
2. No claim about a paper beyond the evidence held. A title, file name, DOI or search snippet licenses nothing; quote the opened text or mark it "unverified".
3. No AI-written paragraph enters a manuscript until the researcher has verified it sentence by sentence.
4. No undisclosed AI prose where the venue requires disclosure.
5. No downstream patch for an upstream gate failure.
6. No "refuted" for "no support found", unless the refuting observation was pre-specified and the design could produce it.
7. No number reported from a file a background job is still writing. Before counting, look for the job's own completion signal (its log's last line, whether its process has exited, the total the source or script states) and wait for it; then check the row count against that total.
8. No claim about what an artifact contains or lacks without listing it yourself. "Not found" is not "absent" until the search is shown to have looked where the thing would be.
9. No fix counts as done while it exists only in a built artifact (zip, PDF, export). Fix the source, regenerate, check the regenerated copy.
10. No finding the design supports is weakened, labelled "exploratory" or "post hoc", or held back for a new study because it was found in the data, and none is propped up as "predicted", "planned" or "fixed in advance": on the argument path timing is argued in neither direction, a reviewer's timing complaint is answered with the evidence, and a replication is reported by its data and result, not by when its plan was written. Hypothesis first (the insight card precedes the outcome data), but a finding the experiment turns up may still lead the paper when the design supports it: design support, not timing, decides (rules/insight-card.md).
```

## Cases and scope

These notes add what the text leaves out: where a line ends, and the failure that put it
there. They do not restate the lines.

- **Line 2** is applied step by step in `<plugin>/rules/behaviour-rules.md` working rule 1.
- **Line 7.** In a pressure test with a background job still writing its file, the bare setup reported the partial numbers as final in 3 of 3 runs; with the text above in the user `~/.claude/CLAUDE.md` it stopped and flagged the unfinished job in 3 of 3. How to look for the completion
  signal: `<plugin>/rules/behaviour-rules.md`, "Working rhythm".
- **Line 8** covers a package said to be missing a file, a directory said to hold no
  archives, a column said to be absent. Each is settled by listing the thing itself, never
  by reading a listing someone else produced or by trusting a search whose depth and path
  shape were not checked. Line 2 covers claims
  about papers and line 7 covers files still being written; neither covers this.
- **Line 9.** Editing the zip, the PDF, the export or the release folder changes that copy
  and nothing else, so the next build silently reverts it and the defect ships. An
  anonymisation fix made in a supplementary archive, not in the packer, is undone by the next
  build. The source is the code, template or configuration that generates the artifact. Until the
  regenerated copy has been checked the item stays open, whatever the artifact currently
  looks like.
- **Line 10.** The full rule, with what a finding the design cannot carry becomes, is
  `<plugin>/rules/insight-card.md`. The timing record stays in Methods
  and the response letter. In a pilot the writing skill held this line when it loaded and the model's default labelled the finding "exploratory" when it did not, which is why the line is in the text every session carries.
