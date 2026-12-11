# Project layout and version control

A study gathers material for months: notes, sources, instruments, data, logs, drafts. This file
says where each kind lives, what the index holds, what git holds, and when a checkpoint is made.
It is the one home of the layout; `<plugin>/scripts/init_project.py` creates it,
`<plugin>/scripts/check_project.py` checks it, and `<plugin>/scripts/checkpoint_project.py`
makes a checkpoint.

## 1. The layout

Every kind of project material has one folder, and a new kind gets a row in the index before its
first file arrives.

| Folder | Holds | In git |
|---|---|---|
| `RESEARCH_STATUS.md` | state, decisions, open questions | yes |
| `MATERIALS.md` | the index (§2) | yes |
| `Reference/` | the literature (`<plugin>/rules/reference-library.md`) | yes |
| `materials/` | what accumulates: notes, meeting and interview notes, clippings, the assistant's working drafts | yes |
| `materials/private/` | material that names people or must not leave the machine | no |
| `protocol/` | instruments, codebooks, prompts, consent and ethics documents | yes |
| `data/raw/` | data as collected | no; in the manifest (§3) |
| `data/raw-private/` | restricted or identifying data as collected (`<plugin>/rules/platform-data.md` §2) | no; in the manifest |
| `data/derived/` | data a script makes from `data/raw/` | yes, when small |
| `code/` | collection, cleaning and analysis scripts | yes |
| `logs/` | run logs | yes |
| `outputs/` | the kit's records and the study's results: gates, reviews, the preregistration, the results index and log, the artifact ledger `ARTIFACTS.tsv`, figures | yes |
| `paper/` | the manuscript and its submission files | yes |

Data as collected is never edited: a correction is a script in `code/` that writes to
`data/derived/`. A project may add folders; each gets a row in the index.

## 2. The index

`MATERIALS.md` has a row per folder and a dated line per item added to `materials/` or `data/`:
the path, what it is, where it came from. Whoever adds the item writes the line in the same
session, the assistant included. `check_project.py` names every top-level entry and every item of
`materials/` the index does not name.

## 3. What git holds

- Text the project writes is in git: the status file, the index, records, protocol, code, logs,
  drafts.
- `data/raw/`, `data/raw-private/` and `materials/private/` are not; the seeded `.gitignore` says
  so. Files in the two data folders are listed in `data/MANIFEST.tsv` with size and SHA-256, so a
  changed or missing file is seen though git never held it. The manifest holds file names: a
  name that identifies a person is changed before it is recorded.
- A file over 50 MB stays out of git and is listed the same way.
- A repository made here has no remote. Adding one, and every push, is the researcher's act
  (`<plugin>/rules/decision-rights.md` D-COMMIT).

## 4. Checkpoints

A checkpoint is a local commit of what §3 lets git hold, made by `checkpoint_project.py`, which
first records new data files in the manifest and refuses when `check_project.py` fails. It is
made at kickoff and after each gate record is written, when the preferences file
(`<home>/preferences.md`) says commits are made at checkpoints. Where it says "only when asked",
or says nothing, no checkpoint is made and the report lists what is uncommitted (D-COMMIT).
Nothing is pushed in either case.

## 5. A project that already has files

`init_project.py` adds what is missing and moves, renames and overwrites nothing. Files that sit
elsewhere are left in place; `check_project.py` names them, and
a gate record carries its findings under "Also noted", a changed or missing data file under
"Artifact notes".
