# Map, then distill, before freezing

Job: The problem map, the portfolio entries and their defaults, the distillation or the venue's topic-and-design pass, the logged path that ends kickoff, the override and promotion from the idea log.

1. **Map, then distill, before freezing** (SOP Phase 0). If no problem map is on file (SOP Phase 0, first item), build it with the user first, as part of the interview (decision-rights H1), and record its path in project profile §problem_map; the distillation's seed is drawn from it. Read researcher profile §Portfolio (priority
   ladder and its valid-until date, open execution windows, next scheduled idea review),
   §Spine and §Own papers. An empty or expired entry takes its default
   (`<plugin>/rules/decision-rights.md` D-LADDER for the ladder, D-LOGGEDPATH for
   the windows and the review date, where a placeholder date counts as expired and a date
   recorded only by month is D-WINDOW; an empty §Spine is D-SPINE; an empty §Own papers is
   D-OWNPAPERS) and its question
   joins the interview's one batch (`interview.md`) (a profile that gathers its open entries in one block at the top,
   "Open entries, to ask the user once", supplies those questions). An answer is written to `<home>/researcher.md`, dated. Look for a distillation block (`outputs/distillation-<date>.md`, as the distillation writes it) in the project
   files or the conversation. If none is on file, invoke `idea-evaluator` on the idea (its
   Distill a topic row, which runs under that skill's own hard rules): it grades spine fit
   against researcher profile §Spine ("n/a" when none is recorded) and
   runs its kill tests against researcher profile §Own papers (and
   `outputs/group_internal_map.md` when it exists). It reads the target venue's profile,
   `<home>/venues/<venue>.md`; if that profile
   does not exist, or its `## Calibration status` block gives the topic-design pass no
   date, say so and run that pass before the brief is frozen (`brief-audit-capacity.md`;
   decision-rights D-UNCALIBRATED): invoke `venue-review` calibrate mode, topic-and-design
   pass (own papers and a writing digest are optional at Phase 0). The study creates a
   missing profile from `<plugin>/shared/venue-profile-template.md` and fills its block. The
   brief's freeze waits on the pass as `<plugin>/rules/venue-calibration.md` says. Record the profile, or "no profile yet", and while a pass is
   missing the date it is due, in project profile §venue_profiles, and the spine grade in
   §spine_fit. When the distillation takes its logged path, or the override or a promotion
   from the idea log applies, the distillation reports which, and kickoff follows it. On
   the logged path kickoff ends there: the idea-log entry is written, no status file
   is created, and the path taken is reported under "Decided without you". An override
   statement is written, dated, as the first row of the decision log (`create-status-file.md`).
