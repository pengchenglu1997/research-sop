# Anonymization, secrets and reproducibility

Job: The anonymization and secrets scans, the reproducibility package and its grade, and why fixes go in the generator.

## 1. Anonymization scan (double-anonymous venues)

Run `python "<plugin>/scripts/scan_submission.py" <manuscript or
folder> --authors "<every author, comma-separated>" --org "<every author's institution,
semicolon-separated>"` (see the script header for options). The authors and institutions
come from project profile §collaborators plus researcher profile §Identity and, when
present, the private companion `<home>/private/researcher-private.md`
§Identity (read only: a source of names for `--authors`, nothing else from it enters the
package or the record). A fact no file holds follows `<plugin>/rules/decision-rights.md` §3,
with D-COLLAB for author names, affiliations, CRediT roles and form fields. When the
package holds logs or scripts, pass cluster and account names in `--authors` as well. Scan
what will be uploaded (the built PDF and the supplement archive), not only the source
tree; PDFs need pypdf. It reports, with line numbers: author names and initials;
institution and city; self-citation phrasing ("our previous work", "we previously showed")
and citations to the authors' own papers listed with the author names; repository and
dataset URLs that resolve to a personal or lab account; acknowledgments and funding lines;
PDF or DOCX metadata (author, company, last modified by); file names carrying names; and,
as `user path: check by hand`, home, user and cluster-account folders and `user@host`
forms (a cluster login, an e-mail), which are resolved by hand because an account name is
rarely an author name. Text is decoded by its BOM or NUL pattern (UTF-8, UTF-16, UTF-32),
so a UTF-16 file no longer passes as clean; a text file in no readable encoding, like any
file it could not read, is reported UNSCANNED and the script exits 2, never CLEAN; the
scan has not passed until every UNSCANNED or skipped file is made readable and scanned, or
removed from the package. Fix every hit or justify it in one line (a self-citation in the
third person is allowed at most venues; verify from the fetched CFP).

## 2. Secrets scan (every submission, every release)

The same script scans the package folder for credential patterns (`api_key`, `sk-`,
`AKIA`, `token=`, `password`, `.env`, `*_key.json`, `*.pem`) and reports any file that
should not ship. Secrets live outside the deliverable tree from creation (SOP Phase 6); a
hit here means moving the file and checking history, not deleting the line.

## 3. Reproducibility package

```
<package>/
  README.md        what is here, how to regenerate every exhibit, runtime and versions, contact
  environment      requirements.txt or lockfile; interpreter version
  data/            frozen snapshot or access instructions + checksums (sha256 per file)
  scripts/         numbered pipeline scripts; one make_figures.py, one make_tables.py
  outputs/         regenerated exhibits with the same file names as in the manuscript
  LICENSE          code license; data license per field class (bare fact / ToS-bound / copyrighted)
  CITATION.cff
```

**Grade the reproducibility claim; never assert it.** Three grades, and the record says
which one applies:

- **executed**: the package was unpacked and run, and the record says what it produced.
- **documented-not-executed**: the harness and its expected output are described, and
  nothing was run.
- **environment-unavailable**: naming what is missing (no pandas on this machine, no API
  key, data under embargo).

"Documented" and "executed" recorded identically is how a package ships broken. Running it
finds what reading cannot: one archive test surfaced two documentation defects that every
prior read had passed. Never write "verified" for a harness that was only read.

Checks: a fresh clone regenerates every number in the manuscript from the frozen data
(graded above, and if the grade is executed, attested by having run it); every identifier column has provenance and license noted;
ToS-bound data are excluded with a stated access route; checksums verified; the results
index (`outputs/results_index.md`) maps each manuscript number to a script.

## 4. Fixes belong in the generator, never in the artifact

A change made to a built artifact lives only in that copy (red line 9): the source here
is the packer, the template, the script or the configuration, and an item is open until it
is edited, regenerated and the regenerated copy checked. The failure is silent by construction: an anonymisation
rule applied to a supplementary zip rather than to the packer meant a rebuild from source
would again reveal the author count and the shared authorship with a concurrent submission,
and nothing in the zip showed that.

The artifact layer has its own checks, and they are nobody's job by default:

- **The packer is the thing under review**, not its output. Read it for what it includes by
  default, what it excludes, and what it rewrites.
- **Regenerate before shipping** and diff the regenerated artifact against the one you
  inspected. A difference is either a defect or an untracked manual edit; both are open
  items.
- **The build receipt records** what was built, from which commit or file versions, when,
  and the sha256 of what was produced. An artifact with no receipt cannot be shown to be
  the one that was checked.
- Absolute or user-specific paths, scratch directories, and machine names are packer
  defects, not artifact defects, and are fixed there.
- Words drawn into a figure or table that name a count or a set (an axis label "mean of
  five models") come from the generator that writes the numbers. A hand-written label
  survives a regenerated figure unchanged.
