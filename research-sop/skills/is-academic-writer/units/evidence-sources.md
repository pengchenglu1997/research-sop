# Evidence sources and placeholders

Job: Where a claim may come from: the evidence hierarchy L0-L4, the Evidence Map, the write-time provenance rule, the Draft and Final placeholder policy, and the fabrication red-flag families.

This unit stops fabrication in prose that contains numbers, citations, or facts about earlier work, data or results. It acts while planning, before any sentence exists. Review comes too late, because re-reading by the same model tends to accept what that model made up. An invented annotator agreement score looks just as natural on the second reading.

## 1. Legitimate sources and the evidence hierarchy

A factual claim has three possible origins. It comes from the user: a file, a log, a decision in `RESEARCH_STATUS.md`, or the conversation. It comes from something found and verified this session. Or it comes from shared field knowledge. **Model memory is never a source.**

| Level | Source | Can support | Cannot support |
|---|---|---|---|
| **L1 full text / data** | Supplied full paper, data, log, figure or audit record, or a PDF in `Reference/` opened and read | Anything in the source, including what it lacks | Anything beyond the source |
| **L2 abstract** | Abstract only | Topic and main result | Figures, steps or absences |
| **L3 metadata** | Title, authors, year, venue | That the authors studied a topic | Method, numbers, limits or positioning |
| **L0 field common knowledge** | Shared knowledge that needs no citation; the argument stands without it; it has no number, name or comparison | Background only | Any claim the argument depends on |
| **L4 model memory** | Recall with no source held | Nothing | Everything |

If you doubt that a statement is L0, it is not L0.

A borrowed number is tagged empirical, simulated, worked example, model-implied
or rubric reading; only empirical numbers are cited as magnitudes.

This table is the prose face of the SOP's **PDF-in-hand rule** (Phase 1,
cross-cutting): a positioning claim about a paper ("adjacent", "not the same
recipe", "does not handle Y") is L1-only. Abstract-level knowledge licenses
"flagged, to be assessed", never a characterization. In Draft mode that is
the `[UNREAD]` flag; in Final mode the sentence is rewritten to citation
level or deleted.

## 2. The Evidence Map and the mental inventory

For a full paper or a multi-section draft, keep an Evidence Map as a working
file (never inside the manuscript):

```markdown
| ID | Source | Level | Supports | Cannot support | Planned use | Risk |
|---|---|---|---|---|---|---|
| E1 | outputs/freeze_audit_v4.md §3, table 2 | L1 | exact effect sizes, N | none | Results | none |
| E2 | Author (2021), PDF read in full | L1 | design, estimand, magnitude | none | Intro, RW, Discussion | none |
| E3 | retrieval: Author (2023) metadata only | L3 | "studied X" | method, numbers | RW | metadata-only |
| E4 | user: abstract of Y (2025) | L2 | direction of finding | numbers, method | RW | no numbers |
```

Give each source one row in the Evidence Map. Always fill in "cannot support", since it keeps limits in sight. Mark L3 rows `metadata-only`. Exclude L4. For file sources, give the path and the section or table, so that numbers can be traced (SOP Phase 5). A survey response rate, for example, points to its codebook table. For one section, do this without the file. Still settle the sources before drafting any paragraph with citations or numbers.

## 3. Provenance thinking: the write-time rule

Before writing a paragraph, decide which claims it will make and the source of each. Leave out a claim without a source at that point; do not draft it and hope to support it later. If no log gives the number of posts collected, the paragraph does not state one. Draft flags therefore mark what the user still has to supply. They do not mark checks the writer skipped.

## 4. Placeholder policy: Draft mode vs Final mode

The user's SOP uses explicit slots on purpose (Phase 5 "slot discipline":
every unmeasured number is a slot with a slot-key table; measured
descriptives carry an (m) tag). The AI-analyst trust protocol also wants the
assistant's gaps *visible* so they can be audited. So the policy is by mode,
settled once at the start of the task:

**Draft mode (default).** Structured flags are allowed and preferred to
vagueness:

| Flag | Meaning | Resolution owner |
|---|---|---|
| `[VERIFY: what]` | a number or fact not found in the results log or conversation | user supplies, or writer searches the project files |
| `[CITE: claim]` | an empirical claim that needs a citation the user holds | user, or the citation pass |
| `[UNREAD: paper]` | a paper characterized beyond L2/L3 support | close-read per PDF-in-hand rule |
| `⟨slot⟩` | an unrun result, per the SOP slot-key table | filled by table lookup after data |

Flags never carry invented content beside them ("[VERIFY: roughly 40%]" is
fabrication with a fig leaf). Draft-mode tables may hold `--` in value cells.

**Final mode** (SKILL.md hard rule 2). Delivered prose contains no bracketed tags of any kind. A
claim with no source is resolved in this order:

1. Look for a source in project files, in `Reference/` and through session search.
2. If there is a source, use it, and claim only what its level supports.
3. If two or three searches fail, reword so the claim is unnecessary, or remove it.

Anything that genuinely needs the author's decision goes in the turn's
report under "Needs you" (`<plugin>/rules/report.md`), never
inside the prose. A placeholder in Final mode
is an unfinished job, and the "ready" claim is blocked until none remain.

## 5. Fabrication red-flag families, IS edition

The table below lists details a model is prone to make up. They are forbidden unless the user supplied them. When wording like that in the "stop signal" column appears, stop and leave the detail out.

| Family | Stop signal | Rule |
|---|---|---|
| Magnitudes and Ns | "the forum holds about a million posts", "roughly a fifth of replies" | only magnitudes from the results log or Evidence Map |
| Dates and windows | "since the API launched in 2008", "the 2017 purge" | only dates the user's files state; windows exactly as the data dictionary defines them |
| Instrument detail | "Cronbach's alpha of .87", "temperature 0", "a 7-point scale", "two coders, kappa .81" | only what the calibration record or methods skeleton states |
| Mechanisms and causal stories | "because moderators were overloaded" | only mechanisms the user has articulated or the Discussion has been asked to propose, and then hedged as proposal |
| Prior-work characterizations | "X ignores libraries", "no study has combined Y and Z" | L1 only (PDF read) for the first; "to our knowledge" + documented sweep for the second (SOP term-provenance and scoop checks) |
| Identifiers and provenance | DOIs, OCLC numbers, dataset versions, API endpoint names, IRB numbers | only identifiers from the user's files or retrieval |
| Scenarios and beneficiaries | "librarians selecting acquisitions", "publishers negotiating contracts" | only stakes the user named or the framing document lists |

**Specifics the user did not supply stay out of the prose.** This holds for any detail, listed or not. Leaving out is safer than guessing.
