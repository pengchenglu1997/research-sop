# Grill mode: finding the angle by sustained questioning

Job: The questioning dialogue that digs out a paper's angle: what is read first, the angle tree, how each question is asked, divergence moves, when it ends, and its record.

The output is one to three angle cards, in the card format of `distill-seed-and-cuts.md` §2,
plus the grill record. The mode gives no verdict and no scores: evaluating comes after the
grill.

The mode's questions are the service the user asked for: they are asked under
`<plugin>/rules/decision-rights.md` H1 and H2 (its §1), in the form §3 below sets. Every
other question follows that file.

## 1. Before the first question

- **Execution window.** Check researcher profile §Portfolio. During an execution window
  the grill still runs, but it ends in an idea-log entry (`distill-path.md`, the
  logged path) and nothing is queried, piloted or frozen.
- **Read before asking.** Never ask what a file already answers. Read:
  - researcher profile §Spine, §Methodological commitments, §Own papers and §Idea log;
  - the project's `RESEARCH_STATUS.md` and outputs, when there is a project;
  - the library's result pages, when `~/.claude/library-root` names a library
    (`<plugin>/rules/reference-library.md` §6d).

  Then tell the user in one line what was read and which nodes of §2 it already settles.
- **Results already in hand.** Unless the status file already says so, whether outcome
  data have been seen is D-SEENDATA (`<plugin>/rules/decision-rights.md` §3). If the user
  says they have,
  record what was seen in the grill record and follow `<plugin>/rules/insight-card.md`: the insight
  card declares the seen data, and an angle the data suggested is weighed as that file
  says.
- **Open the record.** The record lives at `outputs/grill-<YYYY-MM-DD>-<slug>.md` under the
  working directory, which is the project when there is one. Create `outputs/` if it is
  missing. Never write it under `~/.claude/`: writes there are protected, and the idea log
  receives only the entry made at the close (§5). The record is written in English and
  updated after every answer (§6).
  - If a record for this idea exists, read it and resume at its first open node.
  - The record is what lets a long grill survive a compacted context.

## 2. The angle tree

The nodes come in dependency order, the stake before the belief and long before the data:
an angle is dug out from who it matters to, not from what can be measured. Each has a test
for when it counts as resolved.

| # | Node | Resolved when |
|---|---|---|
| 1 | Observation | one concrete instance is named: a case, a number, an output, an episode the user saw |
| 2 | Phenomenon | what happens in the world, beyond the instance, in plain words |
| 3 | Stake and bearer | the four lines of the stake test are written in the user's words: who is affected outside the sub-field and who can act, what they do today, what changes by the direction of the result, and the social question (`<plugin>/rules/idea-audit.md` §0); a line the user cannot yet write is parked as a reading or a conversation, not skipped |
| 4 | Belief and holder | what someone believes or relies on that this would correct, who holds it, and what they do because of it (`<plugin>/rules/spine-and-logic-chain.md` §0, fields 1–3) |
| 5 | What the field would predict | what a reader of the nearest field would expect here, and where the user thinks that expectation fails |
| 6 | Mechanism | why it happens, in one sentence |
| 7 | Rivals | the boring explanation, and every established account that predicts the same observation |
| 8 | Discriminating condition | a condition where the user's account and a rival predict different outcomes |
| 9 | Data and access | which data carry the evaluation and their role; the access tier the design needs (project profile §access_tier; `<plugin>/rules/idea-audit.md` F7, F7b) |
| 10 | Case and reason | why this platform, record or population: its prominence plus the property the design needs |
| 11 | Venue | the candidate venues, and whether each has a profile (`<plugin>/rules/venue-calibration.md`) |
| 12 | Headlines | the headline if it works and if it fails, and how a null will be read (`distill-seed-and-cuts.md` §2 card, `kill-tests.md` test 5) |
| 13 | Cheapest kill | the count, lookup or pilot of two days at most whose result would end the angle |

How the tree is walked:
- An answer that settles several nodes resolves all of them.
- A node whose answer depends on an unresolved earlier node waits for it.
- The user may park a node ("I don't know yet"). It then becomes a reading or kill-test
  item in the record.

**Node 5 is where novelty is tested, early.** When the user states the angle, run a quick
blind filing on it (`<plugin>/rules/novelty-audit.md` §2, idea mode). Use that section's run mode:
headless where available (`<plugin>/rules/external-systems.md` X-CLI), otherwise in-session and labelled, since an in-session filing
sees the project's memory. Put the established result back to
the user as a question: "A reader of <field> would expect <result>. What does your account
say that theirs does not?" Results recalled from memory are marked unverified. The answer
feeds nodes 7 and 8.

## 3. How each question is asked

**One question per turn, asked open: no recommended answer and no options inside it.**
This form is chosen so that the assistant's view does not anchor
the angle before the user has stated their own. The question names its node and, in one
clause, why it matters now.

After each answer, in this order:
1. **Settle.** Restate in one sentence what the answer settled.
2. **Push back once.** Choose the most useful of these:
   - the assistant's own take;
   - the strongest objection;
   - a rival that predicts the same observation;
   - a contradiction with an earlier answer;
   - a request for one concrete instance, when the answer was vague.

   If the user holds their position and gives a reason, record it as decided and move on.
   The decision is theirs.
3. **Record.** Update the record.
4. **Ask** the next question.

Further rules:
- **Signs of a vague answer:** an abstraction with no instance; "people", "society", "the
  field"; "interesting", "understudied", "no one has looked at"; a method named where a
  question should be. Ask for the instance before going on.
- **No praise.** Do not call an angle good, promising or novel before nodes 5 and 8 are
  resolved; after that, say only what the tests showed.
- **Look instead of asking.** When files or a quick search can answer a question, look and
  report rather than ask. A literature claim recalled from memory carries "unverified"
  (red line 2).
- **The user sets the pace.** "Faster" means two or three related questions per turn.
  "Your view first" means the take comes before the question. Note the change in the
  record and keep it until the user's next change of pace.

## 4. Divergence: generating angles, not only testing one

At nodes 4–5, and again whenever an angle stalls, offer two to four alternative cuts, one
line each. The user picks, merges or kills them (H1). Each cut names the move that made it:

| Move | The cut it produces |
|---|---|
| Invert | the opposite belief: why would anyone hold it, and what would show it? |
| Change the unit | item, then list, then user, then platform, then institution |
| Change the comparator | against which record, system, group or time |
| Swap the bearer | the same finding, read from the stake of a different group |
| Move the layer | exposure, then choice, then belief (`<plugin>/rules/identification-and-access.md` §4) |
| The boring version | what would make the result trivial; the condition that rules it out becomes the angle |
| The four cuts | phenomenon-, measurement-, consequence- or comparison-first (`distill-seed-and-cuts.md` §2) |
| Spine pull | how the angle extends the researcher's spine (`worth-doing-filters.md` W1) |

A cut that rests on a literature fact carries that fact's verification status.

## 5. When the grill ends

The grill ends when both of these hold:
- nodes 1–8, 12 and 13 are resolved or explicitly parked;
- the user accepts one angle sentence: who it matters to, the claim, the belief it corrects,
  and the rival it beats.

It also ends whenever the user stops it. There is no question quota. A raw idea usually
needs a dozen exchanges or more, and the assistant does not close the grill early on its
own.

At the close:
1. Write one to three angle cards in the `distill-seed-and-cuts.md` §2 card format.
2. Run `<plugin>/rules/novelty-audit.md` in idea mode on the chosen angle.

## 6. The record

The record's form is `templates/grill-record.md`.

Provenance: the question discipline follows the "grill me" pattern for planning dialogues
(one question at a time, walking a decision tree until shared understanding), adapted so that
the question is asked open, and so that novelty is tested at node 4.
