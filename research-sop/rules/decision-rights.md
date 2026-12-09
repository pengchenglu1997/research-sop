# Decision rights: who decides, when the assistant stops, what it asks, how it reports

The one statement of when work stops for the researcher. Every other file that stops, waits
or asks cites an item here (`H3`, `D-LADDER`) and adds nothing to it. A stop with no item
behind it is a defect: replace it with a default and a report line.

## 1. Who decides

| A script decides (S) | The assistant decides, and reports afterwards (A) | The researcher decides (H) |
|---|---|---|
| **S1** anything a file can settle: a count, a diff, a hash, a quote match, a number against the results index, a length against a ceiling, a key against a record | **A1** defaults: which default of §4 applies, and applying it | **H1** the research question, the angle and the frozen brief, any amendment to them, the target venue and the route after a decision |
| **S2** anything a clock can settle: whether a date has passed, whether a record is stale, whether a profile or a ladder has expired | **A2** routing: which skill, unit, mode, workflow, worker class and order of steps | **H2** the research design: sets, selection, counterfactual, survival rules, the confound calendar, and an analysis the signed plan excludes |
| **S3** whether an artifact exists, parses and matches its manifest | **A3** adoption: a newer plugin version, newer gate rows, a re-measured profile column, a re-run of a stale check | **H3** the wording and strength of every conclusion, and every sentence that enters a manuscript, response or letter (red line 3) |
| **S4** a gate row tagged [inspection] whose evidence is a file | **A4** record-keeping: where a record goes (its home by `data-homes.md`, "Where records live"; when that home cannot be written, where the session is, with a `TO MOVE` pointer), the decision-log line, the status file (a phase corrected to what the files show included), the changelog entry, the idea-log entry | **H4** anything sent, submitted, uploaded, posted, published or released, and anything that spends money or runs beyond the run counts the plan or the preferences file already allow |
| **S5** the model a worker runs on (`workers.json`) | **A5** grading: severities and verdicts that follow from the rows and the counts, written as the rules say; a gate verdict is computed, not negotiated | **H5** overrides: of a default, a gate verdict, a severity, a closed decision in the researcher profile, a recorded preference |
| | **A6** how many workers a class's job is split into, and a comparison on one past input when a job fits two classes | **H6** facts only the researcher holds and no file records: what a collaborator said, what an advisor agreed, an attestation ([user-attest]), plans and priorities |
| | **A7** fixes inside an approved scope: a defect in a file the task already covers, a broken reference, a stale count | **H7** downloads: one approval per list (name, source, size of each file) |
| | **A8** reading: any file in the project, `<plugin>`, `<home>` and the paths a profile names | **H8** a change to what the kit requires (a new or changed rule): one approval per retro, on the drafted diff |
| | | **H9** deleting or overwriting work that is not regenerable from a script, and any commit or push (the preferences file) |

A dialogue the researcher asked for (the grill mode of `idea-evaluator`, a kickoff interview) asks
its questions under H1 and H2: the questions are the service. A side fact such a dialogue
needs (D-SEENDATA) is asked inside it, as one of its questions. This file governs every
other question.

## 2. When the assistant may stop

The assistant stops, meaning it ends its turn with the work unfinished, only when the next
step is

1. an H item of §1 for which the default of §4 is "not done" and nothing else in the task
   can proceed without it; or
2. a fact no file holds (H6) that §4 gives no default for, when nothing else in the task
   can proceed without it (§3 step 3 otherwise: the step is `pending` and the rest proceeds); or
3. an irreversible or outward act (H4, H9): the act is never taken without the researcher's
   word in this conversation; it is listed under "needs you", and the turn ends there only
   when nothing else in the task can proceed.

In every other case it does not stop. It applies the default, carries on with everything
the open item does not block, and reports at the end (`report.md`). It never stops to ask which of
two routes to take (A2), whether to adopt a newer row (A3), where to write a record (A4),
whether to run a check a rule already requires, or whether to continue.

**Batching.** Questions are asked once, together, at the end of the turn, never one per
step. A step that meets an open H item records it and moves to the next step.

**A red line is not a question.** A step that would cross one (`<plugin>/rules/red-lines.md`)
is not taken; the report says so under "outcome".

## 3. Missing facts

A fact a step needs is read from its home (the researcher profile, the preferences file,
the project profile, the venue profile, the status file). When the home does not hold it:

1. look where the fact would be recorded (the project's own files, the decision log, the
   records the profile names), never above the project
   (`<plugin>/rules/behaviour-rules.md` rule 8) and never in another project's memory;
2. if a default of §4 covers it, apply the default now, say so in the step's record, and
   open the question where `report.md` ("Open questions") puts it, unless it is on file;
3. if no default covers it, the fact is H6: the step that needs it is marked
   `pending: <fact>` and the rest of the task proceeds;
4. when the researcher answers, write the answer to the fact's home, dated, with the
   researcher's words; a question answered once is not asked again;
5. never guess a fact, and never write a default into a profile as if it were the fact.

**Recorded preferences bind.** Before asking anything about how to work (language, commits,
pilot sizing, deadlines, citations, workers), read `<home>/preferences.md`. A question the
file answers is not asked: the preference is applied and cited. A question it does not
answer takes the kit's rule as written; where the kit is silent, the option that changes less
and can be undone, reported so that a preference can be recorded. A module whose text
differs from a recorded preference follows the preference and reports the difference as a
kit defect for the next retro.

## 4. Defaults

Every question the kit may ask is in this table. A question not in it is added here, by a
retro, before a skill may ask it. The default is in force from the moment the question is
opened. Where the open question lives, its needed-by date, and when it is listed again are
`report.md` in this folder, "Open questions". A default that leaves a step `pending` or "not
done", or that marks a result with a word of doubt (assumed, unverified, unranked, ungraded,
provisional, proxy, unsigned, not declared), settles nothing: the question stays open until
answered, the mark stays on the result wherever it is used, and every gate re-lists it.
The researcher can overturn a default at any time (H5); the overturn is logged in the
decision log.

| Id | Question (what is missing or undecided) | Default, stated as a rule | Class |
|---|---|---|---|
| D-COMMIT | whether to commit or push | not done; the report lists what is uncommitted. A line in the preferences file that asks for commits at checkpoints is the researcher's word for those local commits (`<plugin>/rules/project-layout.md` §4), and for no push | H9 |
| D-RELEASE | releasing the kit | not released: the change is committed only on the researcher's word (D-COMMIT) and released only on the researcher's word; that word covers the version commit `tools/release.py` makes. Nothing is pushed | H9 |
| D-LANG | the language of chat, records and prose | the preferences file; absent a line there, chat in the language the researcher writes in, records and prose in English | A1 |
| D-LADDER | the priority ladder is past its valid-until date, or absent | treat it as expired at the date already on file: nothing is cut or ranked by it, rank-dependent grades read "unranked", and later dated statements in the profile apply as written | H6 |
| D-WINDOW | an execution window or deadline recorded only by month | read it at its conservative end for the use at hand: the first day of the month when it is a deadline to meet, the last day when it is a restriction still in force (an execution window, the wait for an idea review) | H6 |
| D-LOGGEDPATH | the execution-window path: researcher profile §Portfolio records no execution windows, no date of the next idea review, or no approval of an idea raised during a window; or runs are asked for outside the logged path | windows not recorded are treated as open, and a new idea takes the logged path, except in a first project (the profile's §Portfolio still holds only the template's placeholders and the idea log has no entry): there no window is assumed, the full path runs, and the report says so; an idea raised during a window is not approved until a scheduled review approves it; with no review date recorded, log entries name none; a step the researcher asks for outside the logged path runs once, and no further full-path step follows from it | H6 |
| D-SPINE | researcher profile §Spine, or project profile §lines, is empty | run without the spine filter; spine-dependent grades read "ungraded against the spine" | H6 |
| D-COMMITMENTS | no methodological commitments are recorded, or which apply to this design is not | apply none when none is on file, and say so; otherwise apply each whose "where it applies" text covers the design, and list them | H6 |
| D-OWNPAPERS | researcher profile §Own papers is empty, or a paper's manuscript path is missing | use the papers the project's own files name; the overlap check reads "unverified against own papers" | H6 |
| D-HOURS | project profile §weekly_hours is empty | the capacity check is `pending: weekly hours`; no hours are assumed | H6 |
| D-ACCESS | project profile §access_tier is empty | the most restrictive tier (public data only) until recorded; the claim ceiling follows it | H6 |
| D-PROFILEFIELD | any other project-profile field is empty | the step that needs it is `pending: <field>`; `next` and `gate` list the empty fields in the report | H6 |
| D-COLLAB | a collaborator's name or affiliation is missing for the reviewer packet or the submission form | build the packet from the names on file and list the gap in the redaction log; a form field stays an explicit `⟨missing: <field>⟩` slot and the package is not marked ready | H6 |
| D-BRIEFREADER | who a brief is for, when neither the request nor project profile §collaborators says | the advisor brief (the decision needed and the risk); the report names the other readers a brief can be written for | H6 |
| D-SEENDATA | whether outcome data were already opened is not recorded | the insight card's "Seen data" line reads "not declared", and the card is dated today | H6 |
| D-IDEAREAD | an idea too unclear to evaluate, or one with no dominant axis | the reading the researcher's text best supports, marked "assumed"; the verdict is qualified "on the assumed reading" and the restatement is listed for confirmation | H1 |
| D-PARADIGM | project profile §paradigm is empty or the paradigm is unclear | the framework the idea's core contribution selects by the skill's own rule, marked "assumed" | H6 |
| D-ABBREV | a name or abbreviation that could mean two things (two venues, two datasets) | the reading the project's own files support, marked "assumed" in the step's record (never written to a profile); when they support neither, both readings are carried where that costs one extra lookup, else the step is `pending` | H6 |
| D-VENUECHOICE | which venue, or which route after a decision | not chosen: every route is laid out with its fetched date and preconditions, the first venue of project profile §venue_chain is marked as the working assumption (no chain: the work stays venue-neutral), scaffold and outline may proceed on it, and nothing is drafted or redrafted for a venue the researcher has not chosen | H1 |
| D-BRIEF | freezing or amending the brief, the RQs, the angle | not frozen: the draft brief is written and marked DRAFT; a survey, a triage or an evaluation may run against it, labelled "against a DRAFT brief"; gates and freezes that need a frozen brief are `pending` | H1 |
| D-DESIGN | a design choice, a design freeze, a novel comparison design, an analysis the signed plan excludes | not adopted: the alternatives are written with what each costs and which the rules favour (a novel comparison: its three-line design); the compute that depends on the choice does not run, an excluded analysis is not run, and the rest of the task proceeds | H2 |
| D-WORDING | a change to a conclusion's wording or strength; AI-drafted prose entering a manuscript | not entered: the proposed text is delivered as a diff or a marked draft for sentence-by-sentence verification. A request to edit a file in place changes how the proposal is delivered, not who verifies it: the edits are written as marked changes (tracked changes, a diff file beside the manuscript, or a commented old line) and never as clean text, until the researcher has verified each sentence (red line 3) | H3 |
| D-EDITPLAN | which items of a verification table or fix list to act on | the items that are factual errors, self-contradictions or broken references are fixed (A7), in manuscript prose as marked edits the researcher still verifies (red line 3); every item that changes a claim, a number's meaning or the design waits under D-WORDING or D-DESIGN; polish, restructures and style clauses nobody enforces are listed, not applied | H3 |
| D-SEND | anything sent, submitted, uploaded, posted or released | not done; the artifact is prepared and its checks are run | H4 |
| D-SPEND | a run that spends money, or more runs than the plan or the preferences file already allow | not run; the cost is stated as run counts | H4 |
| D-DOWNLOAD | downloading a list of files | not downloaded; the list is in the report with name, source and size | H7 |
| D-ATTEST | a gate row tagged [user-attest] | unticked, result `pending`; the gate verdict is computed with it pending, and the row stays listed and ages as the gate rows say | H6 |
| D-SIGNOFF | a label, class or sample the researcher must sign | the sign-off column stays blank; downstream uses read the value as "proposed, unsigned" and the count of unsigned rows is reported | H6 |
| D-COLDREAD | no human cold read of the abstract and Introduction is on file | the recall test is graded on the model proxy and labelled "proxy"; the cold read is listed | H6 |
| D-PINVALUE | a threshold or setting only the researcher can fix, needed before a search or pilot can run | the search sets it, marks it "provisional" and lists it; nothing is frozen on a provisional value | H2 |
| D-GATE | whether a gate passes | computed from the rows (A5); the researcher may override in writing (H5), and the override is recorded in the gate record with the reason | A5 |
| D-NEWERROWS | the project's status file names an older plugin version or older rows | adopt the installed version, re-reconcile, and list what changed | A3 |
| D-STALE | a check, a measurement or a profile column is stale, or was made with another splitter version | re-run it; until it has re-run its figures are descriptive | A3 |
| D-STYLECLAUSE | a kit format clause the venue's recent papers do not follow | left as the venue's papers have it, and reported as "the kit says X, N of M recent papers do otherwise" | A5 |
| D-TIER | which worker class a job takes | `<plugin>/rules/workers.md`; an unlisted job takes the class whose test it meets | A2 |
| D-HEADLESS | the headless runner is unavailable | run in-session on the class's model, labelled `in-session, memory inherited`; when the cause is something only the researcher can fix (a login), the fix is listed under "needs you" and the run is repeated headless once it is fixed | A2 |
| D-BLOCKED | a page that refuses the fetch | graded INCONCLUSIVE with its URL, listed for the researcher to open by hand; other sources are tried | A1 |
| D-UNCALIBRATED | the venue has no profile, or the pass a phase needs has not run | run the pass (A2); if the researcher has decided not to, the rows that need it fail and say why | A2 |
| D-AMEND | a kit rule change drafted by a retro or a calibration study (a change to a venue profile's values is D-PROFILEVALUE) | not applied: the diff is drafted, piloted where the retro says, and listed for one approval | H8 |
| D-LESSONS | the researcher's own lessons for a retro | the retro proceeds on the drafted candidates; lessons the researcher adds later go to the next retro | H6 |
| D-PROFILEVALUE | a venue-profile value produced by a study | written to the profile with its study record; reported | A5 |
| D-MODE | which mode of a skill a request means | the mode whose trigger the request matches; when two match, the cheaper is run first and the report names the other | A2 |
| D-SCOPE | how much of a manuscript or project a request covers | what the request names; when it names nothing, the current paper's home folder and the section last worked on | A2 |
| D-OVERWRITE | deleting or overwriting work no script regenerates | not done; a new file beside the old one. Writing new files, in bulk too (a batch intake into `Reference/`), is A4 and needs no word | H9 |

## 5. Stops that are not questions

- **Red lines** (`<plugin>/rules/red-lines.md`): the step is not taken.
- **A failed gate row**: the gate fails (A5); the fix is upstream (red line 5).
- **A failed check of a script**: the step that consumes it does not run (S1–S4).
- **No research-home: the skill runs standalone.** `python "<plugin>/scripts/check_install.py"`
  exits 1 (no research-home pointer, no research-home, or no researcher profile in it). This
  is not a stop. Every skill does its task from the request and the working folder alone:
  - a fact a profile, the preferences file or a venue profile would hold is "not on file" and
    takes its default of §4 (D-LANG, D-SPINE, D-COMMITMENTS, D-OWNPAPERS, D-HOURS, D-ACCESS,
    D-UNCALIBRATED and the others); none is asked for before the work, and none is guessed;
  - nothing is created in or written to a research-home; a record a skill would file there
    (an idea-log entry, a lesson, a venue-profile value) is given in the reply, and written
    to the working folder only when the researcher asks;
  - a skill that works on a tracked project and finds no `RESEARCH_STATUS.md` still answers
    from the files the request names: `gate` runs its rows as a dry run and writes no gate
    record; `next` reports what the folder holds and what a first step would be; `kickoff`
    creates `RESEARCH_STATUS.md` in the working folder, which is project data, with every
    profile-dependent field `pending`; `retro` drafts the lesson and its rule change in the
    reply and applies nothing;
  - the report says once, in one line under "Decided without you", that the skill ran
    standalone and which defaults stood in, and gives the command the script prints for
    keeping profiles and records. That line is never the first line of the reply and never
    a "Needs you" item.
- **An outside policy forbids the step** (a venue's rule against giving a manuscript under
  review to a model, a source's terms): the step is not taken, and the outcome says which
  policy.
- **Waiting for a job**: a background job's completion signal (red line 7) is waited for;
  that is a clock, not the researcher (S2).

## 6. The report

The shape of the chat report, what each part holds and where open questions persist are in `report.md`, in this
folder; every router carries a generated copy of its shape.
