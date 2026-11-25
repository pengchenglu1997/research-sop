# Real mode: a reading aid for the user's own review

Job: The AI-policy check and the reading aid one sub-agent prepares for a paper the user reviews.

For a manuscript the user has been asked to review. SKILL.md hard rule 5 (the venue's AI
policy) comes first. When permitted, run one sub-agent with the user's own expertise profile and the
venue's form, a `judge`-class worker on that class's model (`<plugin>/rules/workers.md`: the paper is
someone else's work); it produces a reading aid: the claim map, what the paper asks the reader to
accept, where the evidence is thin, and the questions worth asking. The user writes the
submitted review themselves, in their own voice and judgment (`<plugin>/rules/decision-rights.md`
H3); the draft is never submitted or sent as generated (H4, D-SEND).
