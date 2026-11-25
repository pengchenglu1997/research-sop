# The full calibration study: inputs, steps 1-5, workflows and cost

Job: The study every paper gets against its venue: inputs, measuring, reading, synthesis by aspect, adversarial verification and the completeness critic, the workflows that run them, and the cost.

The 3–6 paper set of `<plugin>/shared/calibration-set.md` serves one panel. Every paper also gets a full calibration study
against its venue, its two passes at the times `<plugin>/rules/sop/cross-cutting.md`, "Venue
calibration, every paper", sets. The topic-and-design pass
may run alone at Phase 0, with the design-topic workflow, when a distillation needs a
profile that does not exist yet; own papers and the writing digest are optional inputs to
it. Until a pass has run, the venue is uncalibrated (`<plugin>/rules/venue-calibration.md`). Run the study with the shipped
tools named below, never by re-deriving them or by copying another project's inputs.

**Inputs.**
- Six to nine accepted papers (ideally eight or nine) from the last 24 months, full text in `Reference/`, chosen
  by `<plugin>/shared/calibration-set.md` §2, each with its extracted text in `Reference/.text/<stem>.txt` (the intake step of
  `<plugin>/rules/reference-library.md` §2: PyMuPDF for a PDF; for an essay published as a web page,
  the saved page's visible text under the same stem, headings kept as `#` lines). That
  text file is what the measures read and what the workflows take as `papers[].txt`;
  `calib_measure.py --dump-text` writes the measured text of a PDF to the same end. Widen
  the window only as `<plugin>/shared/calibration-set.md` §2 allows, and record the widening and its reason in the profile (a venue's set may be widened for a few papers; record that in its Limits).
- The venue's current CFP and author kit, fetched (URL + date, logged in a fetch note).
- The own draft or design documents, if any (optional at Phase 0), as clean text built
  with `python <plugin>/scripts/own_text.py`.

**Steps.**
1. **Measure first**, with `python <plugin>/scripts/calib_measure.py`
   on the calibration papers' texts and on any own draft:
   - abstract words and sentence stats;
   - body mean sentence length and share over 40 words;
   - number density in Results;
   - figure and table caption lengths;
   - where the references end, by block position on the page, not the page that carries
     the References heading (PDF input only).

   The calibration papers are measured on their text: the PDF (its text layer, plus the
   page, caption and exhibit measures) or, for a venue that publishes essays as web pages,
   the saved page text as a text-only manifest entry (`--manifest`, `{"text": ...}` with
   no `pdf`), with hand marks (`--marks`) where headings are not detected; a draft on its
   built PDF, or on its clean text with `--marks`, never on LaTeX source. A measure whose
   role the documents lack (Results, Discussion, page captions in a web essay) is reported
   empty, and the profile writes "not measured" for its key (`calibration-record.md`). Sentences and
   sections come from one
   splitter, `<plugin>/scripts/textsplit.py`, and sentence
   statistics from `<plugin>/scripts/sentence_metrics.py`.
   Section marks entered by hand are allowed only as a marks JSON labelled manual. Both
   scripts print, per document and role, what the prose filter dropped (table rows,
   captions, label blocks) and file it in the JSON under `dropped`, so no exclusion is
   silent. The step's output is filed in the study folder as one block per tool and
   `textsplit.SPLITTER_VERSION` string (for example, a venue profile's `study-<date>/metrics.json`, block `shipped_tools`, the set re-measured whole), and the
   profile's parameter table carries one value column per splitter version, the running
   splitter's first; a draft is graded only against that column, whose splitter string the
   budget's `ceilings.splitter` names. With `--budget`, the ceilings compare only when that
   field equals the running version; otherwise every check reads "not comparable"
   (descriptive, never MAJOR), and a placeholder or prose ceiling is INVALID with exit 2
   (`<plugin>/shared/budget-file.md`). Numbers from
   different splitter versions are never compared. The Discussion screen,
   `python <plugin>/scripts/disc_screen.py`, measures the same
   papers for the profile's thresholds (venue profile §param discussion_screen).
2. **Read**: one reader per paper fills a structured card with verbatim quotes. The
   writing card covers title, abstract moves, Introduction, Results, exhibits,
   Discussion, Limitations, ethics, checklist and LLM or audit practice. The design and
   topic card covers phenomenon, case choice, novelty argument, scope, RQ type, design
   family, comparison, N, repetitions, validation, statistics, registration, robustness,
   threats and cost.
3. **Synthesize by aspect.** The aspects:
   - title and abstract;
   - Introduction;
   - Results and exhibits;
   - Discussion, reasoning and Limitations;
   - methods and transparency;
   - prose, length and structure;
   - topic selection;
   - study design and its bar;
   - implications for the project's pipeline.

   Each synthesis gives norms (the SOP's threshold, `<plugin>/rules/sop/cross-cutting.md`,
   "Venue calibration, every paper", counted per axis over the papers that apply), free variables, a bar table against the
   own draft or design when there is one, quote-backed moves, and candidate skill
   amendments.
4. **Verify adversarially**, one checker per aspect:
   - every quote is checked against its source text by the workflow's `quotes` step, which
     runs `<plugin>/scripts/verify_quotes.py` over the cards, each synthesis and each
     checker's repaired quotes; the checker reads only the quotes the script flagged, the
     result carries them in `quote_checks`, and the session does not re-run the script
     after the workflow;
   - every norm count is re-checked, and a norm below threshold is demoted;
   - any move that changes a number, deletes a protected qualifier, adds net words to
     the argument sections, or rests on one paper while presented as a norm is dropped;
   - over-engineering claims are kept only where no accepted paper does anything
     comparable and a reviewer cannot see the effort.
5. **Criticize for completeness** with one critic: missing aspects, contradictions
   between aspects and their resolution, the ten most valuable lessons, and pivot-level
   flags.

**Workflows.** Run order, the args schema, the runtime (the Workflow tool) and a
sequential-subagent fallback are in `<plugin>/skills/venue-review/workflows/README.md`,
with an `*.args.example.json` beside each workflow.
- Steps 2–5, writing pass: `<plugin>/skills/venue-review/workflows/writing-calibration.js`.
- Steps 2–5, topic and design pass:
  `<plugin>/skills/venue-review/workflows/design-topic-calibration.js`; it runs alone at
  Phase 0, with no own papers and no writing digest.
- Step 6 (`calibration-record.md`), amendment check: `<plugin>/skills/venue-review/workflows/verify-amendments.js`.

Every venue and project fact (the venue, the CFP text, the papers, the own drafts, the
aspects, the researcher and project profile paths) goes in the args, and the args used are
saved with the evidence.

**Cost.** A pass takes one reader per paper, a synthesizer and a checker per aspect, and
one critic.
Run the study once per venue, and again
on the SOP's re-run triggers, not per cycle or per draft. Between runs, two cheap checks
re-measure each revision round:
`python <plugin>/scripts/calib_measure.py --own <key>=<path>` on the
own draft alone, with `--budget` on the project's budget file (graded only when its
`ceilings.splitter` matches, step 1), and the one-pass recall test.
