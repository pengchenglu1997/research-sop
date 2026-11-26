# Submission final checklist

Job: The format check graded against the author kit and published practice, and the list closed before and after upload.

The readiness verdict matches the ❌ count of the list below.

Formatting is checked against the **format authority** (`<plugin>/shared/venue-requirements.md`, "Format
authority": which kit, what it decides, and its fetch this cycle with URL and date).

**Calibrate the soft rules against published practice before reporting a violation.** A
kit is written as though every clause were enforced, and many are not. Check the recent
papers in the venue profile's calibration set (`<home>/venues/<venue>.md`, Calibration; built per
`<plugin>/shared/calibration-set.md`) and grade each format
finding three ways. Without a venue profile the venue is uncalibrated
(`<plugin>/rules/venue-calibration.md`): the hard rules below still apply, and the soft rules are graded
"unverified".

- **Hard, never calibrated away**: page or word limit, template version, anonymization,
  required statements, reference style. These are checked mechanically at submission or by
  a chair, so a violation is a violation whatever anyone published.
- **Enforced in practice**: the kit states it and the recent papers comply. Report as a
  violation and fix it.
- **Not enforced in practice**: the kit states it and several recent accepted papers do
  otherwise. Report it as "the kit says X; N of M recent papers at this venue do
  otherwise" and the clause is left as the venue's papers have it (decision-rights D-STYLECLAUSE). In one check, bold in headings and
  in-figure type below nine point were literal kit violations, while a 2026 paper at the
  same venue carried several hundred bold characters and another had in-figure text at
  about three point. A checklist that flags those as defects spends the author's attention
  on things no one enforces, and the items that do matter get read with the same
  scepticism.

Say which grade each finding got. A format report with no grades is a list of everything
the kit ever said.

- ✅/❌ Template version, page or word limit and what counts toward it, reference style (fetched author kit, URL + date)
- ✅/❌ Figures meet the kit's column width, minimum font, file format, and colour rules
- ✅/❌ Anonymization scan clean or justified
- ✅/❌ Secrets scan clean
- ✅/❌ The upload artifact is unique in the repository, and the copy you are uploading is the one whose sha256 is in the build receipt. Same-name copies across worktrees are normal and not automatically wrong: compare contents (entry names and CRCs) before calling one a defect. **A matching SHA proves identity, never adequacy**, so also enumerate the package against what its README and the paper say it contains
- ✅/❌ Citation pass covers every key the manuscript currently cites: the remainder after subtracting the verification record's keys is empty, and the record postdates the last substantive revision (`citation-verification.md` §2b)
- ✅/❌ Package contents enumerated, not only leak-scanned; the README's title and version match the manuscript it ships with
- ✅/❌ Reproducibility graded executed / documented-not-executed / environment-unavailable, with the grade written down
- ✅/❌ The submission form itself opened at least a week before the deadline, every field and upload slot listed. A material the paper promises (supplement, code, data) with no slot is hosted at an anonymized view-only link, checked anonymous from a logged-out view or the host's API (no names in the project, its contributors, logs or file listing), its download byte-compared (sha256) with the local copy, and the link cited in the paper
- ✅/❌ After upload, every record re-read against the current files. Who may upload and submit is
  `<plugin>/rules/external-systems.md` X-PORTAL (decision-rights H4, D-SEND). Check each form field as displayed (title, abstract, TL;DR, keywords). Fetch the hosted PDF and supplement and compare their sha256 in place: the host's API for a supplement; a fetch and hash in the page for a PDF. A title change reaches every surface that names the paper: the form's title and TL;DR, the hosted project's title, the supplement's file name, root folder and README, and the local file names.
- ✅/❌ The paper's state is updated in the same step as the upload record:
  - its home's `Status:` line reads `submitted <upload date>` and names the venue;
  - its copies open with the same word and date: researcher profile §Own papers, project profile §papers, and the auto-memory pointer line;
  - the home's uncommitted changes are listed (commits are made when the researcher asks, `<plugin>/rules/decision-rights.md` D-COMMIT);
  - `python <plugin>/scripts/check_status.py` reports no drift.

  The rule is `<plugin>/rules/paper-state.md`. The same applies to a withdrawal, with `withdrawn`.
- ✅/❌ Statements written in the venue's categories
- ✅/❌ Figures pass the `figure-audit.md` audit; vector export; alt text where the venue asks for it
- ✅/❌ Every number traces to `results_index.md`, or, where there is none, to the results, data and log files at hand (`check_numbers.py --results`, then the missing ones by hand); citation pass clean
- ✅/❌ Submitted 24 h before the deadline; confirmation saved to `outputs/`
- ✅/❌ `RESEARCH_STATUS.md` decision log updated; `/research-sop:retro` scheduled for the decision
