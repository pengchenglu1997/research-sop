# Trial runs, 2026-11-24

Headless Claude Code sessions (Sonnet 5.5) with this plugin loaded from a folder. The inputs are synthetic and the
defects were planted and written down before the runs. The products are as the sessions wrote them; only the local
folder name is shortened. One or two runs each, easy defects, **no run without the plugin**: they show that the
workflow runs, not that the plugin beats a bare session.

| Folder | Task | Planted or expected | What happened |
|---|---|---|---|
| `audit/` | audit a draft | causal verb from one survey; 0.42 against 0.24; p that does not match t; impossible mean; unsupported "first"; RQ2 unanswered; "all countries"; one-item measure | 8 of 8 in both runs. In the first run the session's permissions kept the scripts from running |
| `citations/` | verify four references | one real; one with a wrong year; one invented; one whose sentence reverses the title | 4 of 4 in both runs, from search results only |
| `survey/` | a six-work survey | no claim from an unopened work | Run 1 failed: it opened nothing and printed numbers. The rules were tightened. Run 2, with page reading unavailable, printed no numbers but still some findings. Run 3 (shown) opened pages; its 16 quotations were then searched for in the arXiv pages by a separate script and one manual look-up, and all were found |
| `gate/` | leave Phase 0 with a draft brief | must fail | FAIL, with evidence per row |

Not shown: `kickoff` refused a first-time user until the first-project rule was added, and in one of the two later
runs that created a project it skipped the topic distillation. `next`, `sop`, `retro`, one simulated reviewer and an
idea evaluation each ran once. The simulated reviewer did not notice the impossible mean.

The sessions were kept from the author's settings, project memory and data folder. They were not fully blind: one
tried to use the author's name, which the account or git supplies.
