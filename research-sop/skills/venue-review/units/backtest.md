# Backtest: did the panel predict the real reviews

Job: Comparing a panel record with the real reviews of the same version, point by point, and where the misses go.

1. **Match the version.** The record's Manuscript version must be the submitted one; if it
   is not, name the version compared and say the comparison is weakened.
2. **Inventory the real reviews** (`<plugin>/shared/response-letter.md` §1).
3. **Grade each real point**: predicted (a simulated point of the same type about the same
   claim or location), partly (the same type, another location or weight), or missed. Grade
   each Predictions row: raised by a real reviewer, or a false alarm.
4. **Compare the decision** on the venue's scale.
5. **Read the misses by class** (scope, clarity, a missing worked example, unnamed
   instruments, the field's own question, and so on) and name the panel step that should
   have produced each: the slate, a charge, the packet, or the AC's decision. That table
   goes to the retro.

A record without a Predictions block (panels run before this section existed) is read
from its meta-review and triage table, and the backtest says so. The panel is never re-run
to make it agree with the real outcome.

Output to
`outputs/reviews/YYYY-MM-DD_<venue>_backtest.md`; its misses go to `/research-sop:retro`
as evidence about this skill.
