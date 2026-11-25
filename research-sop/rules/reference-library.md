# Reference library: intake, read-in-full log, verbatim quotes, matrix generation

The SOP's most repeated lessons are about literature handling: a lineage asserted from
filenames, a paper attributed from a DOI, agent downloads evaporating in scratch folders,
duplicates arriving from several channels. This file fixes the conventions so that every
skill (deep-research, is-academic-writer, the panel's calibration set) reads and writes
the same library.

## 1. Folder and naming

`Reference/` at the project root. One PDF per work, named
`<FirstAuthor><Year>_<short-title-slug>_<venue-or-tier>.pdf`, where the suffix carries the
citable status: a venue tag (`JCA`, `Poetics`, `JIE`) for peer-reviewed work, `-arxiv` or
`-ssrn` for preprints, `-report` for institutional reports (Pew, Circana), `-thesis`,
`-book`. Supplementary files sit beside the PDF with the same stem and a `_supp` suffix.
Grey literature takes a document-type suffix instead, which also marks it as not peer
reviewed: `-techreport`, `-systemcard`, `-modelcard`, `-blog`, `-talk`, `-essay`,
`-interview` (a published interview; the project's own transcripts are data, not
references). A web-only document is kept as the saved `.html` page, or a PDF print of it,
under the same stem.

A study that gathers its own collection keeps it as a sub-library `Reference/_<name>/`:
the same naming, its own `README.md` log, extracted text in
`Reference/_<name>/_txt/<stem>.txt` in place of `.text/`, and its hashes in the one
`Reference/.hashes`, so the duplicate check in §2 spans every sub-library. The tech-inspiration mode of `deep-research`
(its sub-library filing step) files its documents this
way, with a download log beside the sub-library that records URL, final URL, size, hash,
pages and text characters per file.

`Reference/README.md` is the log: one line per PDF with date added, source URL or DOI,
who added it (human / agent name), read status (`unread` / `abstract` / `methods+data` /
`full`), and the matrix row id once one exists. A paper is L1 evidence only when its read
status is `methods+data` or `full` and the reader was the researcher or a sub-agent whose
verbatim quotes are on file (§3).

## 2. Intake procedure (every arrival, human or agent)

1. Compute the file hash; compare with `Reference/.hashes` (append-only). A hit is a
   duplicate: keep the existing file, log the second channel in README, stop.
2. Rename to convention; extract the text to `Reference/.text/<stem>.txt` so later quotes
   can be verified by grep rather than by re-opening the PDF. Use PyMuPDF (the `pymupdf`
   Python package), which needs no system install:
   `python -c "import pymupdf,sys; open(sys.argv[2],'w',encoding='utf-8').write(''.join(p.get_text() for p in pymupdf.open(sys.argv[1])))" <file.pdf> <out.txt>`.
   `pdftotext` is optional where installed; the session's PDF reader is the last resort.
   For a saved `.html`, store its visible text under the same stem.
3. Append the README line with read status `unread` and the DOI resolved from Crossref
   (metadata verified, not typed from memory).
4. Agent rule: anything a sub-agent downloads goes here in the same session, never to a
   scratch directory. The sub-agent writes only the files it owns (the PDF, its text
   extract) and **returns** the README line and the hash it would add; it never appends to
   `Reference/README.md` or `Reference/.hashes` itself. Step 1 for a parallel batch run
   in the coordinator, against the returned hashes together, so two workers
   that fetched the same paper through two channels are caught as duplicates.

**Shared files have one writer.** `Reference/README.md`, `Reference/.hashes`,
`outputs/related_work_matrix.md`, and every index are written by the coordinating session, in one pass after all
workers of a batch have returned and their outputs have been accepted. A worker owns one
paper's files (its PDF, text extract, quote file) and nothing else. Parallel
appends to one log lose or interleave lines without an error.

## 3. Verbatim quote file

`Reference/quotes/<stem>.md`: every claim the project makes about a paper is backed by a
quote here, with page or section. Format: one block per claim,
`claim → "verbatim sentence" (p. n / §)`. "Read" means the text was actually retrieved and
the quote is in this file; a positioning claim without a quote block is `[UNREAD]` in the
manuscript. Sub-agent readers return these blocks and say COULD NOT OPEN rather than infer.

## 4. Related-work matrix generation

`outputs/related_work_matrix.md`, one row per anchor paper, columns per
`literature-protocol.md` §3 (question | data | method | finding | offers | threatens |
reusable specifics | evidence level | citable status | recipe comparison vs the project's).

Generation by sub-agents, one paper per worker, a new sub-agent each: each receives the PDF text
path, the column list, and the project's one-paragraph design; returns the row plus the
quote blocks for §3; a script checks what can be checked (quotes with `<plugin>/scripts/verify_quotes.py`, keys with `<plugin>/scripts/cite_keys.py`) and the coordinating session reads the rows the script flags (`<plugin>/rules/workers.md` rule 1 and the `extract` class; worker completion is still not acceptance), then writes the accepted rows into the
matrix file in one pass (§2, shared files have one writer). Because the quote check is mandatory and
the fan-out is one worker per paper, these are `extract`-class workers (`<plugin>/rules/workers.md`):
a worker that paraphrases a quote instead of copying it, or infers from a
title rather than saying COULD NOT OPEN, breaks the quote discipline this whole file
exists to enforce. The "offers / threatens" columns are
judgment: when a worker's entry there is thin or hedged, the coordinator rewrites it
itself rather than accepting the weaker read. Rows for papers the researcher has
not close-read are marked `evidence level: L2` and licence only "to be assessed".

## 5. Group-internal map

`outputs/group_internal_map.md`: the researcher's own papers (researcher profile §Own
papers: submitted, registered, or in preparation) and the advisor's and collaborators'
papers, preprints, and in-progress work (project profile §collaborators) on the same data
or question, with one line each on the overlap and the agreed novelty split (who claims
what), dated. A fact no file holds follows `<plugin>/rules/decision-rights.md` §3: an
empty researcher profile §Own papers takes default D-OWNPAPERS. Refresh at kickoff, at framework
freeze, and before submission; a change is a decision-log entry. This is the map no
reviewer will draw for you.

## 6d. Cross-project library (optional)

A project's `Reference/` is that project's record. A researcher may also keep one library
across projects: a git repository that is also an Obsidian vault, with a reference manager
(Zotero) holding the PDFs and the researcher's own highlights. Its path is the one line in
`~/.claude/library-root`; when that file is absent there is no library on this machine,
and every step below is skipped and said so.

A researcher who has none and wants one runs `python "<plugin>/scripts/init_library.py"`, which
copies the empty template `<plugin>/shared/library-template/`, contract included. It is run on
the researcher's request only, never as a step of other work.

The kit knows one file of the library: `_system/CONTRACT.md` under that path. It states the
library's layout, its property schema, the format of a quote row, the commands and the rules
for a reader. Read it before the first read or write; this section names no folder, field
value or tool of the library beyond what follows, so the library can change its layout without
a change here.

- **What lives where.** Everything about a paper itself lives in the library: its brief and,
  once read, its quote ledger. A project keeps only what is relative to the project: its row in the
  related-work matrix (§4), which names the paper by its citation key. The direction is project to library; the library never
  links into a project. Intake (§2) of a paper the library has read uses that reading rather
  than writing a second one of the same PDF.
- **Quotes.** A library quote counts as the verbatim quote §3 asks for only when its ledger
  row is marked verbatim against the PDF page. The library's check command runs the kit's one
  quote check on it (`<plugin>/scripts/verify_quotes.py --ledger`, whose docstring defines
  verbatim); an unchecked, approximate or failed quote counts for nothing.
- **Prior work.** For a novelty or closest-work question on the author's side (the idea
  audit's F1 and its predictability test, `idea-audit.md`; venue-fit Part B,
  `<plugin>/shared/closest-work.md`; a gate's
  retroactive Phase 0), read the library in the order its contract gives (the question, its
  established results, each result's papers and their checked quotes), then search beyond it.
  The library is a starting map and never the whole search. A paper that is missing, unread or
  read only by an assistant is reported as such, never as "no prior result". A simulated
  reviewer never gets this map: it searches the adjacent field itself
  (the domain reviewer's charge in `venue-review`), and the isolation
  bullet below applies.
- **Calibration.** The library is one source for a calibration set (§6), never its sampling
  frame. Selection still follows venue-review, calibrate mode
  (choosing the set). A paper's `calibration_sets` property mirrors the README tag `calibration:<venue>`,
  and its `venue_key` is the venue-profile slug. Papers marked `own_paper` or `own_group`
  are never candidates.
- **Reviewer isolation.** The library path and its papers marked `own_paper` or `own_group`
  together make an own-papers list. Neither goes into a simulated blind reviewer's
  packet or prompt (the panel's packet, `venue-review`; the
  packet builder refuses a packet that names the library path).

## 6. Calibration sets

When the panel or audit mode builds a venue calibration set, papers found online are
added through §2 and marked `calibration:<venue>` in README so the next run starts with
full text instead of abstracts.
