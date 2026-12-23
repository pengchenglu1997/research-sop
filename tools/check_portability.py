#!/usr/bin/env python3
"""Portability lint for the research kit.

Checks that skill, SOP and plugin text can run in any project on any machine:
no drive or home paths outside Provenance lines, no project-memory pointers, no
project facts outside tagged examples and history, no project-possessive wording,
no bare sibling-skill or relative script paths, no venue figures or venue-labelled facts in
rule text (venue_number, venue_label), no machine-specific connector ids (connector_id: an
MCP tool or server id, or a UUID) and no external-system id that the plugin's
rules/external-systems.md does not define (unknown_system), and (by default) that every cited kit path, section
anchor, profile anchor and CONTRACT §4 tool name resolves and that every venue profile
carries every template parameter key (profile_key_missing) and one '## Calibration status'
block in the template's form, its status agreeing with its passes (profile_status), with the
template's sections in the template's order (venue_sections) and a heading that names the venue
(venue_name). A file that is not UTF-8 is
reported (not_utf8) and read with replacement characters.

Two denylists are private and untracked (<research-home>/private/): memory-slugs.txt
(one memory-file slug per line, reported as memory_ref) and denylist.txt (one regular
expression per line for people, submitted titles and account names, reported as
project_fact). Both skip blank and '#' lines. Without them the generic patterns below
still apply, so the lint and --self-test run on a fresh clone; a fixture may declare a
synthetic denylist of its own in a '<!-- denylist: ... -->' comment.

Usage:
  python tools/check_portability.py                 # lint the kit and resolve references (default roots)
  python tools/check_portability.py --no-refs       # text rules only (the --refs flag is kept and is a no-op)
  python tools/check_portability.py --self-test     # planted defects must all be caught
  python tools/check_portability.py --kit <dir> --json out.json --roots <paths>

A third pass (rule private_term; skip with --no-leaks) reads the private companion
<research-home>/private/researcher-private.md at run time: its ```leak-terms block, the
submitted titles of its Own papers rows under review, and its backticked absolute paths. It
matches them against every file that git tracks or would add in the kit and in research-home,
data files included, and masks the term in the report. Without the companion the pass is
skipped and says so.

The researcher's data folder (research-home: venue profiles, the private lists) is found
through ~/.claude/research-home, or --research-home; without one the venue-profile checks and
the private pass are skipped and the lint says so.

Exit codes: 0 clean, 1 violations, 2 self-test failure or bad arguments.
The contract these rules enforce is CONTRACT.md at the kit root.
"""
from __future__ import annotations

import argparse
import fnmatch
import functools
import json
import re
import sys
from dataclasses import dataclass, asdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_KIT = HERE.parent
sys.path.insert(0, str(HERE))
import kitlib  # noqa: E402

PLUGIN = kitlib.PLUGIN  # the plugin folder inside the kit
HOME_TAG = "<home>/"    # how a research-home file is named in a report

# Files that are data or history by design; the lint does not apply to them.
DATA_GLOBS = [
    "tools/*", "tools/**/*", "CONTRACT.md",
    f"{PLUGIN}/vendor/*", f"{PLUGIN}/vendor/**/*",  # third-party modules, kept as received
    f"{PLUGIN}/shared/home-template/*", f"{PLUGIN}/shared/home-template/**/*",  # seed files for a research-home
    f"{PLUGIN}/PROVENANCE.md",  # a provenance record by nature
    f"{PLUGIN}/evals/*", f"{PLUGIN}/evals/**/*",  # eval fixtures: synthetic manuscripts written as their authors
]
SCAN_ROOTS = [PLUGIN, kitlib.USER_SKILLS, "README.md"]
EXTS = {".md", ".py", ".js", ".json", ".txt"}

HISTORY_HEADINGS = re.compile(r"^(#+)\s*(changelog|history|provenance|our history here|version history)\b", re.I)
EXAMPLE_TAG = re.compile(r"Example \([^)]*\b(19|20)\d\d\)")
PROVENANCE_LINE = re.compile(r"^\s*(?:[-*>]\s*)?(?:\*\*)?Provenance:")

RULES = {
    "drive_path": [
        re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]"),
        re.compile(r"/[a-z]/Users/"),
        re.compile(r"\.claude[\\/]+projects[\\/]"),
        re.compile(r"C:\\\\Users"),
        # macOS and Linux home paths, UNC shares and home variables (CONTRACT §1)
        re.compile(r"(?<![\w./<>~-])/(?:Users|home)/[^/\s<>]+/"),
        re.compile(r"\\\\[A-Za-z0-9_.-]+\\[A-Za-z0-9_$.-]+\\"),
        re.compile(r"%USERPROFILE%(?![\\/]\.claude)|\$HOME/(?!\.claude/)"),  # $HOME/.claude/... is the portable form
    ],
    "memory_ref": [
        re.compile(r"\[\[[A-Za-z0-9_-]+\]\]"),
        re.compile(r"(?<![\w.-])memory/"),
        re.compile(r"recorded in (?:their|the user's|user) memory", re.I),
        re.compile(r"\((?:user|project) memory\)", re.I),
    ],
    # generic project facts: submission-number shapes. People, submitted titles and account names come from the research-home's private/denylist.txt
    # at run time (load_denylist) and never sit in tracked code.
    "project_fact": [
        re.compile(r"(?<![\w&/])#[0-9]{4}\b"),
    ],
    "possessive": [
        re.compile(r"\bour (?:paper|papers|submission|submissions|project|projects|draft|drafts|manuscript|manuscripts)\b", re.I),
        re.compile(r"\bours\b|\bthis project\b", re.I),
    ],
    "bare_path": [
        # a sibling skill's file is cited from the plugin root: <plugin>/skills/<skill>/...
        re.compile(r"(?<![\w/.~-])(?:is-academic-writer|venue-review|idea-evaluator|deep-research)/(?:references|units|templates|scripts|workflows|SKILL\.md)"),
        # forms that name no place: a path under the Claude directory other than the pointer
        # files and the release folder, a one-letter prefix, a path relative to the citing skill
        re.compile(r"~/\.claude/(?:research-sop|skill-library|skills/(?:is-academic-writer|venue-review|idea-evaluator|deep-research))\b"),
        re.compile(r"(?<![\w/<>])[PHWVD]/[\w<][\w./<>-]*\.md|(?<![\w/])\.\./[\w-]+/[\w.-]+\.md"),
        # a script run by a relative path collides with the project's own scripts/
        re.compile(r"python3?\s+`?(?:\./)?scripts/"),
    ],
    "unlabelled_venue_number": [
        re.compile(r"\b(?:60|62|70)[- ]word"),
        re.compile(r"\b138\s*[–-]\s*262\b"),
    ],
    # machine-specific connector names (rules/external-systems.md): skill text cites
    # the system's row (X-MAIL, X-ZOTERO, ...), never an MCP tool or server id, whose name
    # differs between machines and is often a UUID
    # (also markdown-escaped "mcp\_\_" and upper-case). Not caught: a server name without the
    # prefix, and a hex id without hyphens, which has the shape of a hash.
    "connector_id": [
        re.compile(r"\bmcp(?:\\?_){2}", re.I),
        re.compile(r"\b[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\b"),
    ],
}
# Rules skipped on exempt lines; connector_id is skipped only on Provenance lines and in
# history sections, not in example blocks, which are read as guidance.
EXEMPT_RULES = ("drive_path", "project_fact", "possessive", "memory_ref", "unlabelled_venue_number")
# An X- id in skill text must be a row of rules/external-systems.md (rule unknown_system,
# on every line: the ids are kit vocabulary, not project facts).
SYSTEM_REF = re.compile(r"(?<![\w-])X-[A-Z][A-Z0-9]+(?![\w-])")
SYSTEM_ROW = re.compile(r"^\|\s*(X-[A-Z][A-Z0-9]+)\s*\|")


SYSTEMS_FILE = f"{PLUGIN}/rules/external-systems.md"


@functools.lru_cache(maxsize=None)
def system_ids(kit: Path) -> frozenset[str]:
    """The ids of the table in rules/external-systems.md, the one home of the external systems.
    Empty when the file is absent."""
    try:
        lines = (kit / SYSTEMS_FILE).read_text(encoding="utf-8").splitlines()
    except OSError:
        return frozenset()
    return frozenset(m.group(1) for ln in lines if (m := SYSTEM_ROW.match(ln)))
# A venue label does not license a number: the figure lives in the profile (CONTRACT §3), so
# "(ICWSM: ...)" is no longer an exemption.
VENUE_NUMBER_OK = re.compile(r"venue profile|venues/<venue>\.md|§param", re.I)

# Venue names the rule-text checks recognise: the fixed list (venues rule text names with or
# without a profile) and every profile's display name, read from its heading up to the first
# comma or " (" ("# ARR, ACL Rolling Review (conference ...)" gives ARR), so a venue that gets
# a profile under <research-home>/venues/ is recognised without an edit.
try:
    RESEARCH_HOME: Path | None = kitlib.research_home()
    RESEARCH_HOME = RESEARCH_HOME.resolve() if RESEARCH_HOME else None
except SystemExit:
    RESEARCH_HOME = None
_FIXED_VENUES = ("ICWSM", "FAccT", "CHI", "CSCW", "CHR", "JCDL", r"Post45(?: DC)?", "JCA", "ICLR",
                 "NeurIPS", "JASIST", "JOHD")


def set_home(home: Path | None) -> None:
    """Name the researcher's data folder for this run (main, and tests that build one)."""
    global RESEARCH_HOME
    RESEARCH_HOME = home.resolve() if home else None


SEEDS = "seeds.md"   # <home>/venues/seeds.md: venue data, read by no profile rule
FORMS = "forms.md"   # <home>/venues/forms.md: the fetched review forms, venue data, not a profile


def venue_profiles() -> list[Path]:
    """The venue profiles of the research-home; none when there is no research-home."""
    # seeds.md and forms.md beside them are data of every venue, not profiles
    return sorted(p for p in (RESEARCH_HOME / "venues").glob("*.md")
                  if p.name not in (SEEDS, FORMS)) if RESEARCH_HOME else []


def rel_of(kit: Path, path: Path) -> str:
    """How a report names a file: kit-relative, or <home>/... for a research-home file."""
    path, kit = path.resolve(), kit.resolve()
    if RESEARCH_HOME and path.is_relative_to(RESEARCH_HOME):
        return HOME_TAG + path.relative_to(RESEARCH_HOME).as_posix()
    return path.relative_to(kit).as_posix() if path.is_relative_to(kit) else path.name


def profile_venue_names(kit: Path | None = None, unparsed: list[str] | None = None) -> list[str]:
    """The display names of the venue profiles; a profile whose heading yields none is added to
    `unparsed` (rule venue_name), since its venue would get no rule-text checks."""
    out = []
    for p in venue_profiles():
        try:
            first = p.read_text(encoding="utf-8-sig", errors="replace").split("\n", 1)[0]
        except OSError:
            continue
        m = re.match(r"#\s+([A-Za-z0-9][\w&.'\u2019 -]{1,79}?)\s*(?:,|\(|$)", first)
        if m:
            out.append(m.group(1))
        elif unparsed is not None:
            unparsed.append(p.name)
    return out


VENUE_NAMES = r"(?:" + "|".join(dict.fromkeys(
    _FIXED_VENUES + tuple(re.escape(n) for n in profile_venue_names(HERE.parent)))) + r")"
_WORD_NUM = r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"

# A venue's figure in rule text, labelled or not: rule text names the venue profile's §param
# key and the figure lives in the profile (CONTRACT §3). Venue profiles, the venue index and
# the review-form cache are venue data and are not scanned for it; a worked figure may stand
# in an `Example (<venue> profile, <year>): ...` line, which is exempt. The pattern is also
# run over each pair of adjacent lines, because a line wrap between the venue's name and its
# figure hid one such line from the single-line scan.
VENUE_IN_RULE = re.compile(
    r"\b" + VENUE_NAMES + r"\b\)?\**[^.;]{0,60}?"
    r"(?:\b(?:\d+|" + _WORD_NUM + r")\s+of\s+(?:\d+|" + _WORD_NUM + r")\b|\b\d+/\d+\b"
    r"|:\s*(?:about\s+|at most\s+|≈)?(?:\.\d|\d+(?![\d-]*\s*(?:—|-)?\s*(?:added|page)))"
    r"|\b\d[\d,.]*\s*[–-]\s*\d[\d,.]*\s*words|median\s+(?:answer\s+)?\d)")

# A venue-labelled fact or rule inside generic rule text ("(ICWSM: the Acknowledgements)",
# "**(ICWSM)** At ICWSM they are ..."): the fact belongs in that venue's profile, cited by
# its §param key, so that every venue is reached the same way and none is the default.
# Not a label: a list of venues as kinds ("At CHI, CSCW and FAccT alike") or a colon that
# introduces a file pointer ("(FAccT: `facct.md`)").
_NOT_LIST = r"(?!\s*(?:,|\band\b|\bor\b|/)\s*" + VENUE_NAMES + r")"
VENUE_LABEL = re.compile(
    r"\(\s*" + VENUE_NAMES + r"(?:\s+\d{4})?\s*:(?!\s*`)"
    r"|(?:^|[.;]\s+|^\s*[-*]\s+|\*\*|\|\s*)\(\s*" + VENUE_NAMES + r"\s*\)\**\s"
    r"|(?:^|[.;]\s+|^\s*[-*]\s+|\*\*|\|\s*)At " + VENUE_NAMES + r"\b" + _NOT_LIST +
    r"|[,;]\s+at " + VENUE_NAMES + r"\b" + _NOT_LIST + r"(?=,|\s+the\b)"
    r"|(?:^|[.;(]\s*|^\s*[-*]\s+)[Ff]or " + VENUE_NAMES + r"\b" + _NOT_LIST + r"(?=,|\s+the\b)"
    r"|\bas at " + VENUE_NAMES + r"\b")

# Inside venue profiles, domain words describe calibration papers; only project identity is barred
# (plus the private denylist, which is appended at run time).
VENUE_PROJECT_FACT = [
    re.compile(r"(?<![\w&/])#[0-9]{4}\b"),
]

# A fixture may declare the path it should be linted as (relative forms resolve from there).
LINT_AS = re.compile(r"<!--\s*lint-as:\s*([\w./-]+)\s*-->")
# A fixture may declare its own synthetic denylist (same line format as the private denylist.txt),
# so that planted name and title lines never depend on the private file.
FIXTURE_DENYLIST = re.compile(r"<!--\s*denylist:(.*?)-->", re.S)
PRIVATE = "private"  # the untracked folder of a research-home
DENYLIST_FILE = Path(PRIVATE) / "denylist.txt"
SLUGS_FILE = Path(PRIVATE) / "memory-slugs.txt"


@dataclass
class Violation:
    file: str
    line: int
    rule: str
    text: str


def load_slugs(home: Path | None) -> list[re.Pattern]:
    """The memory-slug denylist, <research-home>/private/memory-slugs.txt (untracked); without
    it the generic memory_ref patterns still apply."""
    f = home / SLUGS_FILE if home else None
    if f and f.exists():
        slugs = [s.strip() for s in f.read_text(encoding="utf-8").splitlines() if s.strip() and not s.startswith("#")]
        return [re.compile(r"(?<![\w-])" + re.escape(s) + r"(?![\w-])") for s in slugs]
    return []


def parse_denylist(text: str, source: str = "denylist") -> list[re.Pattern]:
    """One regular expression per line; blank lines and '#' comments skipped. An invalid
    pattern stops the run (exit 2) rather than silently dropping the list."""
    out: list[re.Pattern] = []
    for n, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        try:
            out.append(re.compile(s))
        except re.error as e:
            raise SystemExit(f"{source}:{n}: invalid regular expression {s!r}: {e}")
    return out


def load_denylist(home: Path | None) -> list[re.Pattern]:
    """The private name-and-title denylist, <research-home>/private/denylist.txt (untracked);
    with no file, the generic project_fact patterns alone apply."""
    f = home / DENYLIST_FILE if home else None
    if f and f.exists():
        return parse_denylist(f.read_text(encoding="utf-8"), DENYLIST_FILE.as_posix())
    return []


def load_allowlist(kit: Path) -> list[tuple[str, str, str]]:
    f = kit / "tools" / "portability-allowlist.txt"
    rows = []
    if not f.exists():
        return rows
    for raw in f.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        parts = [p.strip() for p in raw.split("|")]
        if len(parts) < 4 or not parts[3]:
            raise SystemExit(f"allowlist row needs 'glob | rule | substring | reason': {raw!r}")
        rows.append((parts[0], parts[1], parts[2]))
    return rows


def allowed(v: Violation, allow) -> bool:
    return any(fnmatch.fnmatch(v.file, g) and (r in ("*", v.rule)) and (s in v.text) for g, r, s in allow)


def is_data(rel: str) -> bool:
    return any(fnmatch.fnmatch(rel, g) for g in DATA_GLOBS)


def exempt_lines(lines: list[str], examples: bool = True) -> set[int]:
    """Line numbers (0-based) inside history sections, Provenance lines, or (when `examples`)
    tagged example blocks."""
    out: set[int] = set()
    hist_level = None
    block_exempt = False
    in_fence = False
    for i, ln in enumerate(lines):
        stripped = ln.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
        m = re.match(r"^(#+)\s", ln)
        if m and not in_fence:
            level = len(m.group(1))
            if hist_level is not None and level <= hist_level:
                hist_level = None
            if HISTORY_HEADINGS.match(ln):
                hist_level = level
        if hist_level is not None:
            out.add(i)
            continue
        if not stripped:
            block_exempt = False
            continue
        starts_item = bool(re.match(r"^\s*(?:[-*+]|\d+\.)\s", ln)) or ln.startswith("|")
        if starts_item:
            block_exempt = False
        if PROVENANCE_LINE.match(ln) or (examples and re.match(r"^\s*(?:[-*+]\s*|\d+\.\s*)?(?:\*\*|\*)?Example \(", ln)):
            block_exempt = True
        if block_exempt or PROVENANCE_LINE.match(ln):
            out.add(i)
    return out


def example_cuts(lines: list[str], exempt: set[int]) -> dict[int, int]:
    """Lines (0-based) where a tagged example passage starts mid-line, mapped to the offset of
    its `Example (<...> <year>)` tag. The passage runs from the tag to the end of the line and
    is exempt like an example block; the text before the tag is ordinary rule text and is
    linted. A line already exempt as a whole (history, Provenance, an example block) is left
    out."""
    return {i: m.start() for i, ln in enumerate(lines)
            if i not in exempt and (m := EXAMPLE_TAG.search(ln))}


def lint_file(kit: Path, path: Path, slugs, allow, denylist=()) -> list[Violation]:
    """`denylist`: extra project_fact patterns (the private list, or a fixture's own)."""
    rel = rel_of(kit, path)
    bad_encoding = None
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as e:
        bad_encoding = Violation(rel, 0, "not_utf8", f"not UTF-8 (byte {e.start}: {e.reason}); re-save as UTF-8")
        text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    exempt = exempt_lines(lines) if path.suffix == ".md" else set()
    provenance = exempt_lines(lines, examples=False) if path.suffix == ".md" else set()
    cuts = example_cuts(lines, exempt) if path.suffix == ".md" else {}

    def head(j: int) -> str:
        """The part of line j that the exemptible rules read: all of it, or the text before
        an inline example passage."""
        return lines[j][:cuts[j]] if j in cuts else lines[j]

    is_venue = (rel.startswith(HOME_TAG + "venues/") and path.suffix == ".md") or rel == VENUE_TEMPLATE
    out: list[Violation] = []
    for i, full in enumerate(lines):
        rules = dict(RULES)
        rules["project_fact"] = RULES["project_fact"] + list(denylist)
        if is_venue:
            rules["project_fact"] = VENUE_PROJECT_FACT + list(denylist)
            rules.pop("unlabelled_venue_number")
        for rule, pats in rules.items():
            if i in exempt and rule in EXEMPT_RULES:
                continue
            if i in provenance and rule == "connector_id":
                continue
            ln = head(i) if rule in EXEMPT_RULES else full
            for pat in pats:
                m = pat.search(ln)
                if not m:
                    continue
                if rule == "unlabelled_venue_number" and VENUE_NUMBER_OK.search(ln):
                    continue
                out.append(Violation(rel, i + 1, rule, ln.strip()[:200]))
                break
        venue_rule_text = i not in exempt and path.suffix == ".md" and not is_venue
        ln = head(i)
        if venue_rule_text:
            nxt = head(i + 1) if i + 1 < len(lines) else ""
            if VENUE_IN_RULE.search(ln):
                out.append(Violation(rel, i + 1, "venue_number", ln.strip()[:200]))
            elif (nxt.strip() and (i + 1) not in exempt and i not in cuts
                  and not VENUE_IN_RULE.search(nxt)
                  and VENUE_IN_RULE.search(ln.rstrip() + " " + nxt.strip())):
                out.append(Violation(rel, i + 1, "venue_number", (ln.strip() + " / " + nxt.strip())[:200]))
            lm = VENUE_LABEL.search(ln)
            if lm:
                # the text around the label, so a long line reports (and an allowlist row
                # matches) the part that fired
                out.append(Violation(rel, i + 1, "venue_label", ln[max(0, lm.start() - 60):lm.end() + 120].strip()))
        if SYSTEM_REF.search(full):
            known = system_ids(kit)
            for sm in SYSTEM_REF.finditer(full):
                if sm.group(0) not in known:
                    out.append(Violation(rel, i + 1, "unknown_system", full.strip()[:200]))
                    break
        if i not in exempt:
            for sp in slugs:
                if sp.search(ln):
                    out.append(Violation(rel, i + 1, "memory_ref", ln.strip()[:200]))
                    break
    if bad_encoding is not None:
        out.append(bad_encoding)
    return [v for v in out if not allowed(v, allow)]


def iter_files(kit: Path, roots: list[str]):
    for r in roots:
        p = kit / r
        if p.is_file():
            rel = p.relative_to(kit).as_posix()
            if is_data(rel):
                print(f"note: {rel} is a data or history file (DATA_GLOBS); the text rules do not apply to it, skipped", file=sys.stderr)
                continue
            yield p
            continue
        if not p.exists():
            continue
        for f in sorted(p.rglob("*")):
            if f.is_file() and f.suffix in EXTS and "__pycache__" not in f.parts:
                rel = f.relative_to(kit).as_posix()
                if not is_data(rel):
                    yield f


# ---------------------------------------------------------------- reference resolution
PATH_FORMS = [
    (re.compile(r"<plugin>/([\w./<>*-]+)"), PLUGIN),
    (re.compile(r"~/\.claude/research-kit/research-sop/([\w./<>*-]+)"), PLUGIN),
    (re.compile(r"<kit>/([\w./<>*-]+)"), "."),
]
# a research-home path is data, absent on a fresh clone: only its first segment is checked
HOME_FORM = re.compile(r"<home>/([\w.<>*-]+)")
HOME_NAMES = {"researcher.md", "preferences.md", "idea-log.md", "inspiration-index.md", "open-questions.md", "README.md",
              *kitlib.HOME_FOLDERS}
# forms resolved from the skill root of the citing file (units/, templates/, scripts/, workflows/;
# references/ is still resolved, so a stale citation of the retired folder is reported)
SKILL_RELATIVE = re.compile(r"(?<![\w/.~<>-])(references|units|templates|scripts|workflows)/([\w./<>-]+)")
ANCHOR = re.compile(r"([\w-]+\.md)`?\s*§\s*(\d+[a-z]?|[A-Z][\w-]*)")
PROFILE_RESEARCHER = re.compile(r"researcher profile §\s*")
PROFILE_PROJECT = re.compile(r"project profile §\s*`?([a-z_]+)")
PROFILE_PARAM = re.compile(r"§\s*param\s+`?([a-z_0-9]+)")
RESEARCHER_TEMPLATE = f"{PLUGIN}/skills/sop/templates/researcher.md"
STATUS_TEMPLATE = f"{PLUGIN}/shared/status-template.md"
VENUE_TEMPLATE = f"{PLUGIN}/shared/venue-profile-template.md"


def profile_keys(kit: Path) -> dict[str, set[str]]:
    """The valid profile anchors: researcher sections, project-profile fields, venue parameter keys."""
    keys: dict[str, set[str]] = {"researcher": set(), "project": set(), "param": set()}
    rt = kit / RESEARCHER_TEMPLATE
    if rt.exists():
        for ln in rt.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^##\s+(.+?)\s*$", ln)
            if m:
                keys["researcher"].add(m.group(1).strip().lower())
    st = kit / STATUS_TEMPLATE
    if st.exists():
        text = st.read_text(encoding="utf-8", errors="replace")
        keys["project"] |= set(re.findall(r"^([a-z_]+):", text, re.M))
        keys["project"] |= set(re.findall(r"\(`([a-z_]+)`\)", text))
    vt = kit / VENUE_TEMPLATE
    if vt.exists():
        for ln in vt.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^\|\s*`([a-z_0-9]+)`\s*\|", ln)
            if m:
                keys["param"].add(m.group(1))
    return keys


def profile_schema_violations(kit: Path, profiles: list[Path] | None = None,
                              template: Path | None = None) -> list[Violation]:
    """Every venue profile's parameter table carries every key of the template's table, so a
    rule citing "venue profile §param <key>" finds a row (a value, "not measured" or "free
    variable") at every venue instead of silently falling back on whichever profile has it.
    Keys the template marks "data venue only" are optional."""
    tpl = template or kit / VENUE_TEMPLATE
    if not tpl.exists():
        return []
    required: list[str] = []
    for ln in tpl.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^\|\s*`([a-z_0-9]+)`\s*\|\s*(.*)", ln)
        if m and not m.group(2).lstrip().startswith("<data venue only"):
            required.append(m.group(1))
    if profiles is None:
        profiles = venue_profiles()
    out: list[Violation] = []
    for p in profiles:
        text = p.read_text(encoding="utf-8", errors="replace")
        sec = re.search(r"^## Venue-tunable parameters\b[^\n]*$(.*?)(?=^## |\Z)", text, re.M | re.S)
        rel = rel_of(kit, p)
        if not sec:
            out.append(Violation(rel, 0, "profile_key_missing", "no '## Venue-tunable parameters' section"))
            continue
        have = set(re.findall(r"^\|\s*`([a-z_0-9]+)`\s*\|", sec.group(1), re.M))
        line_no = text[:sec.start()].count("\n") + 1
        for k in required:
            if k not in have:
                out.append(Violation(rel, line_no, "profile_key_missing", f"`{k}` (write 'not measured' or 'free variable')"))
    return out


# The "## Calibration status" block of a venue profile (shared/venue-profile-template.md): the one home
# of the venue's calibration status (calibration-set.md). Each key once, in a fixed form.
_DATE = r"\d{4}-\d{2}-\d{2}"
STATUS_KEYS = {
    "status": re.compile(r"(calibrated|partial|uncalibrated)$"),
    "topic-design pass": re.compile(rf"({_DATE}|partial {_DATE}|not run)$"),
    "writing pass": re.compile(rf"({_DATE}|partial {_DATE}|not run)$"),
    "papers read": re.compile(r"(\d+|not recorded)$"),
    "facts fetched": re.compile(rf"({_DATE}|not recorded)$"),
    "study record": re.compile(rf"(`[a-z0-9-]+/study-{_DATE}/`|none)$"),
    "run mode": re.compile(r"(headless|in-session, memory inherited|not recorded)$"),
    "open gaps": re.compile(r"\S.*$"),
}
STATUS_LINE = re.compile(r"^- ([a-z -]+?):\s*(.*?)\s*$")


OPTIONAL_VENUE_SECTIONS = ("Best papers",)


def venue_section_violations(kit: Path, profiles: list[Path] | None = None) -> list[Violation]:
    """Every venue profile has the template's '## ' sections, in the template's order, and no
    other; a section named in OPTIONAL_VENUE_SECTIONS may be absent. Headings compare on their
    text before any ' (' gloss. Rule venue_sections."""
    tpl = kit / VENUE_TEMPLATE
    if not tpl.exists():
        return []
    key = lambda h: h.split(" (", 1)[0].strip()
    want = [key(h) for h in re.findall(r"^## (.+?)\s*$", tpl.read_text(encoding="utf-8", errors="replace"), re.M)]
    if profiles is None:
        profiles = venue_profiles()
    out: list[Violation] = []
    for p in profiles:
        rel = rel_of(kit, p)
        got = [key(h) for h in re.findall(r"^## (.+?)\s*$", p.read_text(encoding="utf-8", errors="replace"), re.M)]
        extra = [h for h in got if h not in want]
        missing = [h for h in want if h not in got and not h.startswith(OPTIONAL_VENUE_SECTIONS)]
        order = [h for h in got if h in want]
        if extra:
            out.append(Violation(rel, 0, "venue_sections", f"sections not in the template: {extra}"))
        if missing:
            out.append(Violation(rel, 0, "venue_sections", f"template sections missing: {missing}"))
        if order != sorted(order, key=want.index):
            out.append(Violation(rel, 0, "venue_sections", f"sections out of the template's order: {order}"))
    return out


def profile_status_violations(kit: Path, profiles: list[Path] | None = None) -> list[Violation]:
    """Every venue profile carries one '## Calibration status' block: each key of STATUS_KEYS
    once, in its form; the status agrees with the two passes (calibrated: both run; partial:
    one; uncalibrated: neither, a partial pass not counting); it is the profile's first section;
    every date is a real date, not in the future; the study record is this venue's, exists
    beside the profile, and is "none" only when neither pass has run; no other line sits in the
    block. The template's block must list the same keys. Rule profile_status."""
    tpl = kit / VENUE_TEMPLATE
    out: list[Violation] = []
    if tpl.exists():
        ttext = tpl.read_text(encoding="utf-8", errors="replace")
        tm = re.search(r"^## Calibration status[ \t]*$(.*?)(?=^## |\Z)", ttext, re.M | re.S)
        tkeys = set(re.findall(r"^- ([a-z -]+?):", tm.group(1), re.M)) if tm else set()
        if tkeys != set(STATUS_KEYS):
            out.append(Violation(VENUE_TEMPLATE, 0, "profile_status",
                                 f"the template's block keys {sorted(tkeys)} differ from the checker's {sorted(STATUS_KEYS)}"))
    if profiles is None:
        if not tpl.exists():
            return out
        profiles = venue_profiles()
    today = date.today()
    for p in profiles:
        text = p.read_text(encoding="utf-8", errors="replace")
        rel = rel_of(kit, p)
        heads = [m for m in re.finditer(r"^## Calibration status[ \t]*$", text, re.M)]
        if len(heads) != 1:
            out.append(Violation(rel, 0, "profile_status",
                                 f"{len(heads)} '## Calibration status' blocks (needs exactly one)"))
            continue
        first = re.search(r"^## ", text, re.M)
        if first and first.start() != heads[0].start():
            out.append(Violation(rel, text[:heads[0].start()].count("\n") + 1, "profile_status",
                                 "the block is not the profile's first section"))
        start = heads[0].end()
        nxt = re.search(r"^## ", text[start:], re.M)
        body = text[start:start + nxt.start()] if nxt else text[start:]
        base_line = text[:heads[0].start()].count("\n") + 1
        body = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), body, flags=re.S)
        seen: dict[str, tuple[int, str]] = {}
        for off, ln in enumerate(body.splitlines()):
            if not ln.strip():
                continue
            m = STATUS_LINE.match(ln)
            if not m or m.group(1) not in STATUS_KEYS:
                out.append(Violation(rel, base_line + off, "profile_status",
                                     f"a line that is not one of the block's keys: {ln.strip()[:80]}"))
                continue
            key, val = m.group(1), m.group(2)
            if key in seen:
                out.append(Violation(rel, base_line + off, "profile_status", f"'{key}' given twice"))
                continue
            seen[key] = (base_line + off, val)
        for key, form in STATUS_KEYS.items():
            if key not in seen:
                out.append(Violation(rel, base_line, "profile_status", f"'{key}' missing"))
            elif not form.match(seen[key][1]):
                out.append(Violation(rel, seen[key][0], "profile_status",
                                     f"'{key}: {seen[key][1]}' is not in the template's form"))
        if all(k in seen and STATUS_KEYS[k].match(seen[k][1]) for k in ("status", "topic-design pass", "writing pass")):
            run = sum(bool(re.fullmatch(_DATE, seen[k][1])) for k in ("topic-design pass", "writing pass"))
            want = {2: "calibrated", 1: "partial", 0: "uncalibrated"}[run]
            if seen["status"][1] != want:
                out.append(Violation(rel, seen["status"][0], "profile_status",
                                     f"status '{seen['status'][1]}' but the passes make it '{want}'"))
        for key, (ln_no, val) in seen.items():
            for d in re.findall(_DATE, val):
                try:
                    when = date.fromisoformat(d)
                except ValueError:
                    out.append(Violation(rel, ln_no, "profile_status", f"'{key}': {d} is not a date"))
                    continue
                if when > today:
                    out.append(Violation(rel, ln_no, "profile_status", f"'{key}': {d} is in the future"))
        if "study record" in seen:
            ln_no, val = seen["study record"]
            sm = re.fullmatch(r"`(([a-z0-9-]+)/study-\d{4}-\d{2}-\d{2})/`", val)
            if sm and sm.group(2) != p.stem:
                out.append(Violation(rel, ln_no, "profile_status",
                                     f"study record `{sm.group(1)}/` belongs to another venue"))
            elif sm and not (p.parent / sm.group(1)).is_dir():
                out.append(Violation(rel, ln_no, "profile_status",
                                     f"study record `{sm.group(1)}/` not found beside the profile"))
            passes = [seen[k][1] for k in ("topic-design pass", "writing pass") if k in seen]
            if val == "none" and any(v != "not run" for v in passes):
                out.append(Violation(rel, ln_no, "profile_status",
                                     "study record 'none' although a pass has a date"))
    return out


def skill_root(kit: Path, rel: str) -> Path | None:
    parts = rel.split("/")
    if len(parts) >= 4 and parts[0] == PLUGIN and parts[1] == "skills":
        return kit / parts[0] / parts[1] / parts[2]
    return None


def resolve_refs(kit: Path, files, lint_as: dict[Path, str] | None = None) -> list[Violation]:
    out = []
    md_index: dict[str, list[Path]] = {}
    for top in (PLUGIN, "tools", "CONTRACT.md", "README.md"):
        base = kit / top
        for f in ([base] if base.is_file() else base.rglob("*.md")):
            if "vendor" not in f.relative_to(kit).parts[1:2]:
                md_index.setdefault(f.name, []).append(f)
    keys = profile_keys(kit)
    heads_cache: dict[Path, list[str]] = {}

    def heads(c: Path) -> list[str]:
        if c not in heads_cache:
            heads_cache[c] = [h.lstrip("#").strip() for h in c.read_text(encoding="utf-8", errors="replace").splitlines() if h.startswith("#")]
        return heads_cache[c]

    for f in files:
        rel = rel_of(kit, f)
        virtual = (lint_as or {}).get(f, rel)
        text = f.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        exempt = exempt_lines(lines) if f.suffix == ".md" else set()
        cuts = example_cuts(lines, exempt) if f.suffix == ".md" else {}
        root = skill_root(kit, virtual)
        for i, ln in enumerate(lines):
            if i in exempt:
                continue  # examples, provenance and history may name files that no longer exist
            if i in cuts:
                ln = ln[:cuts[i]]  # an inline example passage is skipped like an example block
            for pat, base in PATH_FORMS:
                for m in pat.finditer(ln):
                    tail = m.group(1).rstrip(".,;:)`'\"")
                    if "<" in tail or "*" in tail:
                        continue
                    if tail.startswith("vendor/hkust"):
                        continue  # optional third-party modules, not shipped in the public tree
                    target = kit / base / tail
                    if not target.exists() and not target.with_suffix("").exists():
                        out.append(Violation(rel, i + 1, "dangling_path", m.group(0)))
            for m in HOME_FORM.finditer(ln):
                first = m.group(1).rstrip(".,;:)`'\"")
                if "<" not in first and "*" not in first and first not in HOME_NAMES:
                    out.append(Violation(rel, i + 1, "dangling_path", m.group(0) + " (no such entry in a research-home)"))
            if root is not None:
                for m in SKILL_RELATIVE.finditer(ln):
                    tail = m.group(2).rstrip(".,;:)`'\"")
                    if "<" in tail or not tail:
                        continue
                    target = root / m.group(1) / tail
                    if not target.exists():
                        out.append(Violation(rel, i + 1, "dangling_path", f"{m.group(1)}/{tail}"))
            for m in ANCHOR.finditer(ln):
                name, anchor = m.group(1), m.group(2)
                before = ln[:m.start()]
                if before.endswith("/"):
                    continue  # a path: the path forms cover kit paths, and outputs/... is the project's
                cands = md_index.get(name, [])
                if not cands:
                    out.append(Violation(rel, i + 1, "dangling_anchor", f"{m.group(0)} (no such file in the kit)"))
                    continue
                ok = False
                for c in cands:
                    for htxt in heads(c):
                        if anchor[0].isdigit():
                            a = re.escape(anchor)
                            if (re.match(rf"(?:§\s*)?{a}[.:\s)]", htxt + " ")
                                    or re.search(rf"\b(?:Stage|Step|Phase|Section|Part|Group)\s+{a}\b", htxt)
                                    or re.search(rf"§\s*{a}\b", htxt)):
                                ok = True
                        elif anchor.lower() in htxt.lower():
                            ok = True
                if not ok:
                    out.append(Violation(rel, i + 1, "dangling_anchor", m.group(0)))
            # profile anchors (CONTRACT §2): researcher profile §<Section>, project profile §<field>, §param <key>
            for m in PROFILE_RESEARCHER.finditer(ln):
                rest = ln[m.end():]
                if rest.startswith("<"):
                    continue  # the template form "researcher profile §<Section>"
                words = re.findall(r"[A-Za-z]+", rest)[:3]
                if len(words) < 3 and i + 1 < len(lines):  # a section name wrapped onto the next line
                    words += re.findall(r"[A-Za-z]+", lines[i + 1])[: 3 - len(words)]
                if not words:
                    out.append(Violation(rel, i + 1, "dangling_anchor", "researcher profile § (no section named)"))
                    continue
                hit = any(" ".join(words[:n]).lower() in keys["researcher"] for n in range(len(words), 0, -1))
                if not hit and keys["researcher"]:
                    out.append(Violation(rel, i + 1, "dangling_anchor", f"researcher profile §{' '.join(words)}"))
            for m in PROFILE_PROJECT.finditer(ln):
                if keys["project"] and m.group(1) not in keys["project"]:
                    out.append(Violation(rel, i + 1, "dangling_anchor", f"project profile §{m.group(1)}"))
            for m in PROFILE_PARAM.finditer(ln):
                if keys["param"] and m.group(1) not in keys["param"]:
                    out.append(Violation(rel, i + 1, "dangling_anchor", f"§param {m.group(1)}"))
    return out


# ---------------------------------------------------------------- the Paths line
# Every SKILL.md binds the three roots in one identical line (CONTRACT §1): only SKILL.md text
# gets ${CLAUDE_PLUGIN_ROOT} substituted, so a skill without the line cannot find the plugin.
# <kit> is bound only in the skills that edit the kit's source (a retro's diff, a calibration
# study's amendments); every other skill reads the plugin and the research-home and nothing else.
KIT_SKILLS = ("retro", "venue-review")
_PATHS_TAIL = ("(exit 1: no research-home, and the skill runs standalone, `<plugin>/rules/decision-rights.md` §5); read no pointer file. "
               "`units/`, `templates/` and `workflows/` are this skill's own folders, under `${CLAUDE_SKILL_DIR}`; "
               "every script is `<plugin>/scripts/<name>.py`.")
PATHS_LINE = ("**Paths.** `<plugin>` is this plugin's root, `${CLAUDE_PLUGIN_ROOT}`; `<home>` is the researcher's data "
              "folder. Take both from one call, `python \"${CLAUDE_PLUGIN_ROOT}/scripts/check_install.py\"`, whose "
              "`plugin:` and `home:` lines print them " + _PATHS_TAIL)
PATHS_LINE_KIT = ("**Paths.** `<plugin>` is this plugin's root, `${CLAUDE_PLUGIN_ROOT}`; `<home>` is the researcher's "
                  "data folder; `<kit>` is the kit's source checkout, which this skill edits. Take all three from one "
                  "call, `python \"${CLAUDE_PLUGIN_ROOT}/scripts/check_install.py\"`, whose `plugin:`, `home:` and "
                  "`kit:` lines print them " + _PATHS_TAIL)


def paths_line_violations(kit: Path) -> list[Violation]:
    """A SKILL.md of the plugin without its Paths line, word for word (rule paths_line): the
    portable entry binds local paths, kit editors carry PATHS_LINE_KIT and other legacy skills PATHS_LINE."""
    out = []
    for f in sorted((kit / PLUGIN / "skills").glob("*/SKILL.md")):
        want = PATHS_LINE_KIT if f.parent.name in KIT_SKILLS else PATHS_LINE
        if f.parent.name == "research-sop":
            want = "**Paths.** Resolve references and scripts from the directory containing this SKILL.md. Resolve study files from the researcher's workspace."
        if want not in f.read_text(encoding="utf-8", errors="replace").splitlines():
            out.append(Violation(f.relative_to(kit).as_posix(), 0, "paths_line",
                                 "the Paths line is missing or reworded (paths_line_violations in "
                                 "tools/check_portability.py)"))
    return out


# rule kit_token: a plugin file names <kit> only inside a kit-editing skill, and the kit's CONTRACT.md
# (which is for the kit's maintainer) only inside retro, the skill that changes the kit's rules.
KIT_TOKEN = re.compile(r"<kit>")
KIT_CONTRACT = re.compile(r"<kit>/CONTRACT\.md|(?<![\w/.])CONTRACT\b")  # the library's _system/CONTRACT.md passes


def kit_token_violations(kit: Path, files, lint_as: dict[Path, str] | None = None) -> list[Violation]:
    out: list[Violation] = []
    for path in files:
        shown = rel_of(kit, path)
        rel = (lint_as or {}).get(path, shown)
        if not rel.startswith(PLUGIN + "/"):
            continue
        parts = rel.split("/")
        skill = parts[2] if len(parts) > 3 and parts[1] == "skills" else None
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        exempt = exempt_lines(lines) if path.suffix == ".md" else set()
        for i, ln in enumerate(lines):
            if i in exempt:
                continue
            if KIT_CONTRACT.search(ln) and skill != "retro":
                out.append(Violation(shown, i + 1, "kit_token", ln.strip()[:200]))
            elif KIT_TOKEN.search(ln) and skill not in KIT_SKILLS:
                out.append(Violation(shown, i + 1, "kit_token", ln.strip()[:200]))
    return out


# ---------------------------------------------------------------- CONTRACT §4 tool names
CONTRACT_BASES = {
    "scripts/": f"{PLUGIN}/scripts",
    "rules/": f"{PLUGIN}/rules",
    "venue-review/workflows/": f"{PLUGIN}/skills/venue-review/workflows",
    "deep-research/workflows/": f"{PLUGIN}/skills/deep-research/workflows",
    "tools/": "tools",
}


def contract_tool_violations(kit: Path, contract: Path | None = None) -> list[Violation]:
    """Every backticked file name in CONTRACT §4 must exist under the folder its paragraph names,
    unless it is followed by '(planned' or contains a glob."""
    contract = contract or (kit / "CONTRACT.md")
    if not contract.exists():
        return []
    rel = contract.relative_to(kit).as_posix() if contract.is_relative_to(kit) else contract.name
    text = contract.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"^## 4\..*?$(.*?)(?=^## \d|\Z)", text, re.M | re.S)
    if not m:
        return []
    start_line = text[:m.start(1)].count("\n") + 1
    out = []
    base: Path | None = None
    last_dir: Path | None = None
    for k, ln in enumerate(m.group(1).splitlines()):
        line_no = start_line + k
        if not ln.strip():
            base = None
            last_dir = None
            continue
        for tm in re.finditer(r"`([^`]+)`(\s*\(planned)?", ln):
            token, planned = tm.group(1), tm.group(2)
            if token in CONTRACT_BASES:
                base = kit / CONTRACT_BASES[token]
                continue
            if planned or "*" in token or " " in token or "<" in token:
                continue
            if "/" in token and token.count("/") >= 1 and not token.endswith("/"):
                target = kit / PLUGIN / "skills" / token if not token.startswith("tools/") else kit / token
                last_dir = target.parent
            elif base is not None:
                target = base / token
                if not target.exists() and last_dir is not None:
                    target = last_dir / token
            else:
                continue
            if not target.exists():
                out.append(Violation(rel, line_no, "missing_tool", token))
    return out


# ---------------------------------------------------------------- private-term leak check
# The text rules skip data files (DATA_GLOBS), and the private denylist only runs where the text
# rules run, so a name or a submitted title written into the researcher profile, the idea log, a
# venue study or a pilot fixture went through unseen. This pass reads the private terms at run
# time and matches them against every file git tracks or would add in the kit and in the
# research-home, data files included, with no Example or History exemption (CONTRACT §3: those
# terms live only in the private companion).
COMPANION = Path(PRIVATE) / "researcher-private.md"
LEAK_BLOCK = re.compile(r"```leak-terms[^\n]*\n(.*?)```", re.S)
ABS_PATH_TICK = re.compile(r"`([A-Za-z]:[\\/][^`\n]+)`")
DRIVE_TERM = re.compile(r"^[A-Za-z]:[\\/]")
LEAK_SKIP = (PRIVATE + "/",)  # in a research-home; git ignores it, this is the second lock
LEAK_SCAN_ANYWAY = {PRIVATE + "/README.md"}  # the one tracked file in that folder
# a submitted title stays private while under review, after a rejection and through a revision
UNDER_REVIEW = re.compile(r"under review|submitted|reject|revis|R&R|resubmi", re.I)
JSON_ESCAPE = re.compile(r"\\u([0-9a-fA-F]{4})")


@dataclass
class Term:
    pattern: re.Pattern
    is_path: bool


def _term(text: str) -> Term:
    """A literal term, whole word, any case; any run of whitespace (a line wrap included)
    between its words; a path matches with either slash."""
    words = lambda s: r"\s+".join(re.escape(w) for w in s.split())
    if DRIVE_TERM.match(text):
        parts = [p for p in re.split(r"[\\/]+", text) if p]
        return Term(re.compile(r"[\\/]+".join(words(p) for p in parts) + r"(?![\w])", re.I), True)
    return Term(re.compile(r"(?<![\w])" + words(text) + r"(?![\w])", re.I), False)


def companion_terms(text: str) -> list[Term]:
    """Terms from the private companion: its ```leak-terms block (one literal per line), the
    §Own papers titles of rows under review, and the drive and top folder of every backticked
    absolute path (a path term is skipped on a Provenance line, where CONTRACT §1 allows it)."""
    text = text.replace("\r\n", "\n")
    terms: list[str] = []
    for m in LEAK_BLOCK.finditer(text):
        terms += [s.strip() for s in m.group(1).splitlines() if s.strip() and not s.strip().startswith("#")]
    own = re.search(r"^## Own papers\b[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not own:
        print("note: the companion has no '## Own papers' section; no submitted titles were harvested", file=sys.stderr)
    else:
        for row in own.group(1).splitlines():
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if row.lstrip().startswith("|") and len(cells) >= 5 and UNDER_REVIEW.search(cells[4]):
                title = re.split(r"\s\(", cells[1])[0].strip().strip("\"'*_“”").strip()
                if len(title.split()) >= 4:
                    terms.append(title)
    for m in ABS_PATH_TICK.finditer(text):
        parts = [p for p in re.split(r"[\\/]+", m.group(1)) if p]
        if len(parts) >= 2:
            terms.append(parts[0] + "\\" + parts[1])
    seen: set[str] = set()
    out: list[Term] = []
    for t in terms:
        if t.lower() not in seen:
            seen.add(t.lower())
            out.append(_term(t))
    return out


def leak_files(kit: Path, roots: list[str] | None, skip: tuple[str, ...] = ()) -> list[Path]:
    """Every file git tracks or would add (not ignored) under the roots of one repository (the
    kit, or a research-home with skip=LEAK_SKIP); the whole repository by default."""
    import subprocess
    cmd = ["git", "-C", str(kit), "ls-files", "-co", "--exclude-standard", "-z"]
    if roots:
        cmd += ["--"] + roots
    try:
        names = subprocess.run(cmd, capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    except (OSError, subprocess.CalledProcessError):
        print("note: git ls-files failed; the private-term check did not run", file=sys.stderr)
        return []
    out = []
    for n in names:
        if not n or (skip and n.startswith(skip) and n not in LEAK_SCAN_ANYWAY):
            continue
        p = kit / n
        if p.is_file() and p.stat().st_size < 5_000_000:
            out.append(p)
    return out


def leak_check(kit: Path, files: list[Path], terms: list[Term], allow) -> list[Violation]:
    """private_term violations. The matched text is masked in the report, so neither the log nor
    the --json file carries the term."""
    out: list[Violation] = []
    for f in files:
        raw = f.read_bytes()
        if b"\0" in raw[:8192]:
            continue
        rel = rel_of(kit, f)
        text = raw.decode("utf-8", errors="replace").replace("\r\n", "\n")
        if f.suffix == ".json":  # json.dump's ensure_ascii writes a name as Bél...
            text = JSON_ESCAPE.sub(lambda m: chr(int(m.group(1), 16)), text)
        lines = text.split("\n")
        hit_lines: set[int] = set()
        for t in terms:  # whole text, so a term wrapped across lines is still found
            for m in t.pattern.finditer(text):
                i = text.count("\n", 0, m.start())
                if t.is_path and PROVENANCE_LINE.match(lines[i]):
                    continue  # a machine path is allowed on a Provenance line (CONTRACT §1)
                hit_lines.add(i)
        for i in sorted(hit_lines):
            ln = lines[i]
            live = [t for t in terms if not (t.is_path and PROVENANCE_LINE.match(ln))]
            masked = ln
            for t in live:  # mask every term on the line, not only the first
                masked = t.pattern.sub("[private term]", masked)
            if "[private term]" not in masked:
                masked = "[private term wrapped across lines from here]"  # never print half a term
            out.append(Violation(rel, i + 1, "private_term", masked.strip()))
    return finish_leaks(out, allow)


def finish_leaks(out: list[Violation], allow) -> list[Violation]:
    """The allowlist sees the whole masked line and exempts it only when the line holds one
    term, so a second private term on an allowed line is still reported; the report keeps the
    first 200 characters."""
    keep = [v for v in out if not (allowed(v, allow) and v.text.count("[private term]") == 1)]
    return [Violation(v.file, v.line, v.rule, v.text[:200]) for v in keep]


def leak_check_git(kit: Path, files: list[Path], terms: list[Term], allow) -> list[Violation]:
    """private_term in what is not file content: tracked paths (a file named after a person)
    and the messages of commits not yet on the upstream branch (checked before a push)."""
    import subprocess
    out: list[Violation] = []
    for f in files:
        rel = rel_of(kit, f)
        if any(t.pattern.search(rel.replace("-", " ").replace("_", " ")) or t.pattern.search(rel) for t in terms):
            out.append(Violation(rel, 0, "private_term", "[file path names a private term]"))
    try:
        log = subprocess.run(["git", "-C", str(kit), "log", "--format=%h%x00%B%x1e", "@{upstream}..HEAD"],
                             capture_output=True, check=True).stdout.decode("utf-8", errors="replace")
    except (OSError, subprocess.CalledProcessError):
        print("note: no upstream branch; unpushed commit messages were not checked", file=sys.stderr)
        log = ""
    for rec in filter(None, (r.strip() for r in log.split("\x1e"))):
        sha, _, msg = rec.partition("\0")
        masked = msg
        for t in terms:
            masked = t.pattern.sub("[private term]", masked)
        if masked != msg:
            first = next(ln for ln in masked.splitlines() if "[private term]" in ln)
            out.append(Violation(f"commit {sha} ({kit.name})", 0, "private_term", first.strip()))
    return finish_leaks(out, allow)


# ---------------------------------------------------------------- self-test
# ---------------------------------------------------------------- the rules layer (CONTRACT §1, §5)
# Checks that keep one home for each thing: dependencies run one way (dependency, below); no file but rules/workers.md and workers.json names a model or a tier
# (model_choice); no file but rules/decision-rights.md tells the assistant to stop, wait or ask
# without citing an item of it (stop_uncited).
RULES_DIR = f"{PLUGIN}/rules"
# the class agents name their class's model too; tools/tests/test_agents.py checks they match workers.json
WORKERS_FILES = (f"{RULES_DIR}/workers.md", f"{RULES_DIR}/workers.json",
                 f"{PLUGIN}/agents/fetch.md", f"{PLUGIN}/agents/extract.md", f"{PLUGIN}/agents/judge.md")
DECISIONS_FILE = f"{RULES_DIR}/decision-rights.md"
MODEL_WORD = re.compile(r"\b(?:haiku|sonnet|opus|fable)\b|\b(?:floor|mid|judge)[- ]tier\b|\bsession(?:'s)? model\b"
                        r"|\bmodel tier\b", re.I)
WORKERS_BLOCK = (re.compile(r"workers:begin"), re.compile(r"workers:end"))
STOP_PHRASE = re.compile(
    r"\bask(?:s|ed)? once\b|\bask(?:s|ed)? (?:the )?(?:user|researcher)\b|\bask(?:s|ed)? before\b"
    r"|\bwait(?:s|ing)? for (?:the )?(?:user|researcher|approval|a yes|sign-?off)"
    r"|\b(?:user|researcher)(?:'s)? (?:approval|go-ahead|sign-?off|yes)\b"
    r"|\b(?:user|researcher) (?:approves|has approved|confirms|signs off)\b|\buntil (?:the )?(?:user|researcher) "
    r"|\bstop and (?:ask|wait)\b|\bconfirm with (?:the )?(?:user|researcher)\b|\bget (?:the )?(?:user|researcher)'s\b"
    r"|\bafter approval\b|\bfor approval\b", re.I)
STOP_CITE = re.compile(r"decision-rights|(?<![\w-])[HAS][1-9](?![\w-])|(?<![\w-])D-[A-Z]{3,}")


# A session never writes into the plugin: the release folder is a copy of a commit (CONTRACT §1),
# so a fetched fact, a cache row or an edit written there is wrong where it lands and wiped by the
# next release. Rule plugin_write: a sentence that tells the reader to write, cache, add, append,
# save, store, edit or update, and names a place under <plugin> (a <plugin>/ path, or the file
# itself: "below", "this file", "this table"), unless it says the write never happens there.
WRITE_TO_PLUGIN = re.compile(
    r"\b(?:write|writes|written|cache|caches|cached|add|adds|append|appends|save|saves|store|stores|edit|edits"
    r"|update|updates|record|records|entry)\b[^.;()]{0,60}?\b(?:to|into|in|under|beside)\s+(?:the\s+)?`?"
    r"(?:<plugin>/|\$\{CLAUDE_PLUGIN_ROOT\}|~/\.claude/research-kit|§\s*\d+[a-z]? below\b|this (?:file|table|unit)\b)",
    re.I)
NOT_HERE = re.compile(r"\b(?:never|nothing|not|no|nor)\b", re.I)


def sentences(text: str):
    """(offset, sentence) of a paragraph, split after . ; or : followed by a space."""
    start = 0
    for m in re.finditer(r"(?<=[.;:])\s+", text):
        yield start, text[start:m.start()]
        start = m.end()
    yield start, text[start:]


def plugin_write_violations(kit: Path, files, lint_as: dict[Path, str] | None = None) -> list[Violation]:
    out: list[Violation] = []
    for path in files:
        shown = rel_of(kit, path)
        rel = (lint_as or {}).get(path, shown)
        if not rel.startswith(PLUGIN + "/") or path.suffix != ".md":
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        exempt = exempt_lines(lines)
        for start, text in blocks(lines):
            if start in exempt:
                continue
            for _, s in sentences(text):
                if WRITE_TO_PLUGIN.search(s) and not NOT_HERE.search(s):
                    out.append(Violation(shown, start + 1, "plugin_write", s.strip()[:200]))
                    break
    return out


# rule worker_class: a passage that starts a worker (spawns, runs, starts or has a sub-agent, agent
# or worker do something) names the worker's class (rules/workers.md rule 2: no stage inherits the
# session model; the class gives the model), or points to the file that does.
STARTS_WORKER = re.compile(r"\b(?:spawn|spawns|spawned|start|starts|launch|launches|run|runs|have)\b"
                           r"(?:\s+(?:it|them|each(?:\s+\w+)?|one|a|an|the|its|own|fresh|new|separate|"
                           r"independent|parallel|in|as|per))*\s+(?:sub-?agents?|subagents?|workers?|agents?)\b", re.I)
NAMES_CLASS = re.compile(r"`(?:script|fetch|extract|judge|own-work)`|\b(?:fetch|extract|judge|own-work)[- ]class\b|"
                         r"in-session check|workers\.md|workers\.json|isolated_run|on the model (?:and effort )?"
                         r"the prompt lists", re.I)


def worker_class_violations(kit: Path, files, lint_as: dict[Path, str] | None = None) -> list[Violation]:
    out: list[Violation] = []
    for path in files:
        shown = rel_of(kit, path)
        rel = (lint_as or {}).get(path, shown)
        if not rel.startswith(PLUGIN + "/") or path.suffix != ".md" or rel in WORKERS_FILES:
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        exempt = exempt_lines(lines)
        for start, text in blocks(lines):
            if start not in exempt and STARTS_WORKER.search(text) and not NAMES_CLASS.search(text):
                out.append(Violation(shown, start + 1, "worker_class", text[:200]))
    return out


def skill_file_names(kit: Path) -> set[str]:
    """File names that exist only under skills/ (a rules or shared file may not name them)."""
    skills = {f.name for f in (kit / PLUGIN / "skills").rglob("*") if f.is_file() and f.suffix in (".md", ".js")}
    common = {f.name for top in (RULES_DIR, SHARED_DIR) for f in (kit / top).rglob("*.md")}
    return skills - common - {"README.md", "SKILL.md"}


# rule dependency (CONTRACT §1, "Dependencies run one way"): a file under a skill cites only its own
# units/, templates/ and workflows/, or rules/, shared/, scripts/, vendor/; a file under rules/ or
# shared/ cites nothing under skills/, by path or by a skill file's name; and in rules/ and shared/ a
# skill is named only as a thing to invoke, never as "<skill>'s <something>" (a pointer into its
# internals that no lint can resolve). A calibration study's args name the rule files it measures,
# its object: venue-review's *.args.example.json are the one exemption (its workflows README).
SHARED_DIR = f"{PLUGIN}/shared"
SKILL_NAMES = ("is-academic-writer", "idea-evaluator", "venue-review", "deep-research", "kickoff", "retro",
               "next", "gate", "sop")
SKILL_PATH = re.compile(r"(?<![\w.-])skills/([a-z0-9-]+)/([\w.-]+)")  # its units, templates, workflows or SKILL.md
ANY_SKILL_PATH = re.compile(r"(?<![\w.-])skills/[\w<]")
POSSESSIVE = re.compile(r"`?\b(?:research-sop:)?(" + "|".join(SKILL_NAMES[:6]) + r")`?'s\b"
                        r"|`(?:research-sop:)?(?:next|gate|sop)`'s\b|\bresearch-sop:(?:next|gate|sop)'s\b")
STUDY_ARGS = re.compile(rf"^{PLUGIN}/skills/venue-review/workflows/[\w.-]+\.args\.example\.json$")


def dependency_problem(rel: str, ln: str, name_rx) -> str | None:
    parts = rel.split("/")
    if len(parts) > 3 and parts[1] == "skills":
        if STUDY_ARGS.match(rel):
            return None
        for m in SKILL_PATH.finditer(ln):
            if m.group(1) != parts[2]:
                return f"cites another skill's {m.group(2)} (invoke that skill, or move what both use to shared/)"
        return None
    if rel.startswith((RULES_DIR + "/", SHARED_DIR + "/")) and rel.endswith(".md"):
        if ANY_SKILL_PATH.search(ln):
            return "a rules or shared file cites a path under skills/"
        if name_rx and name_rx.search(ln):
            return f"a rules or shared file names a skill's file ({name_rx.search(ln).group(1)})"
        if POSSESSIVE.search(ln):
            return f"\"{POSSESSIVE.search(ln).group(0)}\" points into a skill: cite a shared/ path, or say to invoke it"
    return None


def blocks(lines: list[str]):
    """(first line index, text) per paragraph, list item or table row."""
    buf: list[str] = []
    start = 0
    for i, ln in enumerate(lines + [""]):
        new_item = bool(re.match(r"^\s*(?:[-*+]|\d+\.)\s", ln)) or ln.startswith("|")
        if (not ln.strip() or new_item) and buf:
            yield start, " ".join(buf)
            buf = []
        if ln.strip():
            if not buf:
                start = i
            buf.append(ln.strip())


def layer_violations(kit: Path, files, lint_as: dict[Path, str] | None = None) -> list[Violation]:
    out: list[Violation] = []
    names = skill_file_names(kit)
    name_rx = re.compile(r"(?<![\w/-])(" + "|".join(re.escape(n) for n in sorted(names)) + r")(?![\w-])") if names else None
    for path in files:
        shown = rel_of(kit, path)
        rel = (lint_as or {}).get(path, shown)
        if not rel.startswith(PLUGIN + "/"):
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        md = path.suffix == ".md"
        exempt = exempt_lines(lines) if md else set()
        cuts = example_cuts(lines, exempt) if md else {}
        in_block = False
        for i, full in enumerate(lines):
            if WORKERS_BLOCK[0].search(full):
                in_block = True
            ln = full[:cuts[i]] if i in cuts else full
            if i not in exempt:
                why = dependency_problem(rel, ln, name_rx)
                if why:
                    out.append(Violation(shown, i + 1, "dependency", f"{why}: {ln.strip()[:180]}"))
            if rel not in WORKERS_FILES and i not in exempt and not in_block and MODEL_WORD.search(ln):
                out.append(Violation(shown, i + 1, "model_choice", ln.strip()[:200]))
            if WORKERS_BLOCK[1].search(full):
                in_block = False
        # a red line is not a question (decision-rights §5), so its file is not read for stops
        if md and rel not in (DECISIONS_FILE, f"{RULES_DIR}/red-lines.md"):
            for start, text in blocks(lines):
                if start in exempt:
                    continue
                if STOP_PHRASE.search(text) and not STOP_CITE.search(text):
                    out.append(Violation(shown, start + 1, "stop_uncited", text[:200]))
    return out


# ---------------------------------------------------------------- trigger phrases (CONTRACT §1)
# Routing has two layers: a skill's description picks the skill, its SKILL.md picks the units. A
# phrase two descriptions both claim leaves the first layer to chance (rule trigger_twice). Read:
# the sentence that opens with "Triggers:" or "Use when the user ...", up to the next sentence;
# in it, every double-quoted phrase, and every unquoted comma-separated item in Chinese.
TRIGGER_LEAD = re.compile(r"Triggers?:|Use when the user\b")
TRIGGER_END = re.compile(r"\.\s+(?=[A-Z])|$")
QUOTED_PHRASE = re.compile(r"\"([^\"\n]+)\"|“([^”\n]+)”")
CJK = re.compile(r"[㐀-鿿]")
HTML_COMMENT = re.compile(r"<!--.*?-->")


def front_matter_blocks(text: str, every: bool = False) -> list[tuple[str, list[tuple[int, str]]]]:
    """(name, [(line number, description line), ...]) of the front matter at the top of a
    SKILL.md, or with every=True of each '---' ... '---' block that holds a name (a fixture)."""
    lines = text.splitlines()
    out, i = [], 0
    while i < len(lines):
        if lines[i].strip() == "---" and (every or i == 0):
            j = next((k for k in range(i + 1, len(lines)) if lines[k].strip() == "---"), None)
            if j is None:
                break
            block = list(enumerate(lines[i + 1:j], start=i + 2))
            name = next((ln.split(":", 1)[1].strip() for _, ln in block if ln.startswith("name:")), None)
            desc: list[tuple[int, str]] = []
            for k, (no, ln) in enumerate(block):
                if ln.startswith("description:"):
                    desc.append((no, ln[len("description:"):].strip().lstrip(">-|").strip()))
                    for no2, ln2 in block[k + 1:]:
                        if re.match(r"^[\w-]+:", ln2):
                            break
                        desc.append((no2, ln2.strip()))
                    break
            if name:
                out.append((name, desc))
            if not every:
                break
            i = j + 1
            continue
        i += 1
    return out


def trigger_phrases(desc: list[tuple[int, str]]) -> list[tuple[str, int]]:
    """(normalised phrase, line number) for each trigger phrase of one description."""
    text, owner = "", []
    for no, ln in desc:
        ln = HTML_COMMENT.sub("", ln).strip()
        if text:
            text += " "
            owner.append(no)
        text += ln
        owner += [no] * len(ln)
    out: list[tuple[str, int]] = []
    for lead in TRIGGER_LEAD.finditer(text):
        end = TRIGGER_END.search(text, lead.end()).start()
        seg_start, seg = lead.end(), text[lead.end():end]
        for q in QUOTED_PHRASE.finditer(seg):
            phrase = q.group(1) or q.group(2)
            out.append((phrase, owner[min(seg_start + q.start(), len(owner) - 1)]))
        rest = QUOTED_PHRASE.sub(lambda m: "," + " " * (len(m.group(0)) - 1), seg)
        for item in re.finditer(r"[^,，;；、]+", rest):
            word = re.sub(r"^\s*(?:or|and)\s+", "", item.group(0)).strip(" .:()")
            if word and CJK.search(word):
                out.append((word, owner[min(seg_start + item.start(), len(owner) - 1)]))
    return [(re.sub(r"\s+", " ", p).strip(" .?!").lower(), no) for p, no in out]


def trigger_violations(kit: Path, files: list[Path] | None = None, every: bool = False) -> list[Violation]:
    """A trigger phrase claimed by two skills' descriptions (case-insensitive)."""
    if files is None:
        files = sorted((kit / PLUGIN / "skills").glob("*/SKILL.md")) + sorted((kit / kitlib.USER_SKILLS).glob("*/SKILL.md"))
    seen: dict[str, str] = {}
    out: list[Violation] = []
    for f in files:
        rel = rel_of(kit, f)
        for name, desc in front_matter_blocks(f.read_text(encoding="utf-8", errors="replace"), every):
            for phrase, no in trigger_phrases(desc):
                first = seen.setdefault(phrase, name)
                if first != name:
                    out.append(Violation(rel, no, "trigger_twice", f'"{phrase}" is claimed by {first} and {name}'))
    return out


def self_test(kit: Path) -> int:
    fx = kit / "tools" / "fixtures" / "planted"
    files = sorted(fx.glob("*.md"))
    if not files:
        print("self-test: no planted fixtures found", file=sys.stderr)
        return 2
    slugs = load_slugs(RESEARCH_HOME)
    failures = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        lines = text.splitlines()
        # the fixture's own synthetic denylist only, never the private one: the self-test
        # must give the same result on every machine
        fixture_denylist = []
        for dm in FIXTURE_DENYLIST.finditer(text):
            fixture_denylist += parse_denylist(dm.group(1), f"{f.name} denylist")
        expected = {}
        for i, ln in enumerate(lines):
            m = re.search(r"<!-- expect: ([\w_]+)(?: (if-slugs))? -->", ln)
            if m:
                if m.group(2) == "if-slugs" and not slugs:
                    continue  # the slug denylist is private and may be absent on this machine
                expected[i + 1] = m.group(1)
        clean = {i + 1 for i, ln in enumerate(lines) if "<!-- expect: none -->" in ln}
        la = LINT_AS.search("\n".join(lines[:5]))
        if "contract" in f.name:
            found = contract_tool_violations(kit, f)
        elif "trigger" in f.name:
            found = trigger_violations(kit, [f], every=True)
        elif "profile" in f.name:
            found = profile_schema_violations(kit, [f])
            # the negative case: a key the template marks "data venue only" is never reported
            tpl_rows = (kit / VENUE_TEMPLATE).read_text(encoding="utf-8", errors="replace").splitlines()
            optional = {m.group(1) for m in (re.match(r"^\|\s*`([a-z_0-9]+)`\s*\|\s*<data venue only", r)
                                             for r in tpl_rows) if m}
            for v in found:
                if any(f"`{k}`" in v.text for k in optional):
                    print(f"FALSE POSITIVE {f.name}: optional key reported: {v.text}")
                    failures += 1
            if not optional:
                print(f"MISSED {f.name}: the template marks no key 'data venue only'")
                failures += 1
        else:
            found = lint_file(kit, f, slugs, [], fixture_denylist)
            if "layer" in f.name:
                found += layer_violations(kit, [f], {f: la.group(1)} if la else None)
                found += plugin_write_violations(kit, [f], {f: la.group(1)} if la else None)
                found += worker_class_violations(kit, [f], {f: la.group(1)} if la else None)
                found += kit_token_violations(kit, [f], {f: la.group(1)} if la else None)
            if "refs" in f.name:
                found += resolve_refs(kit, [f], {f: la.group(1)} if la else None)
        got = {(v.line, v.rule) for v in found}
        for ln_no, rule in expected.items():
            if rule == "none":
                continue
            if (ln_no, rule) not in got:
                print(f"MISSED {f.name}:{ln_no} expected {rule}")
                failures += 1
        for v in found:
            if v.line in clean:
                print(f"FALSE POSITIVE {f.name}:{v.line} {v.rule}: {v.text}")
                failures += 1
    print(f"self-test: {len(files)} fixture files, {failures} failure(s)")
    return 0 if failures == 0 else 2


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    ap.add_argument("--refs", action="store_true", help="resolve cited paths and anchors (the default; kept for older callers)")
    ap.add_argument("--no-refs", action="store_true", help="text rules only, no reference resolution")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json", type=Path, help="write violations as JSON")
    ap.add_argument("--roots", nargs="*", default=SCAN_ROOTS)
    ap.add_argument("--research-home", type=Path, help="the researcher's data folder (default: the path in "
                    "~/.claude/research-home); venue profiles and the private lists are read there")
    ap.add_argument("--no-leaks", action="store_true",
                    help="skip the private-term check (every git-tracked file against the private companion)")
    a = ap.parse_args()
    try:  # a console in a legacy code page (GBK, cp1252) must not crash on a printed path
        sys.stdout.reconfigure(errors="replace")
        sys.stderr.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass
    kit = a.kit.resolve()
    if a.research_home:
        set_home(a.research_home)
    home = RESEARCH_HOME
    if a.self_test:
        return self_test(kit)
    if home is None:
        print("note: no research-home (~/.claude/research-home); venue profiles and the private lists were not read",
              file=sys.stderr)
    slugs = load_slugs(home)
    denylist = load_denylist(home)
    allow = load_allowlist(kit)
    whole = a.roots == SCAN_ROOTS
    files = list(iter_files(kit, a.roots))
    profiles = venue_profiles() if whole else []
    vs: list[Violation] = []
    for f in files + profiles:
        vs.extend(lint_file(kit, f, slugs, allow, denylist))
    if not a.no_refs:
        vs.extend(v for v in resolve_refs(kit, files + profiles) if not allowed(v, allow))
        vs.extend(v for v in paths_line_violations(kit) if not allowed(v, allow))
        if whole or any(r in ("CONTRACT.md", ".") for r in a.roots):
            vs.extend(v for v in contract_tool_violations(kit) if not allowed(v, allow))
        if whole:
            vs.extend(v for v in profile_schema_violations(kit) if not allowed(v, allow))
            vs.extend(v for v in profile_status_violations(kit) if not allowed(v, allow))
            vs.extend(v for v in venue_section_violations(kit) if not allowed(v, allow))
            vs.extend(v for v in layer_violations(kit, files) if not allowed(v, allow))
            vs.extend(v for v in plugin_write_violations(kit, files) if not allowed(v, allow))
            vs.extend(v for v in worker_class_violations(kit, files) if not allowed(v, allow))
            vs.extend(v for v in kit_token_violations(kit, files) if not allowed(v, allow))
            vs.extend(v for v in trigger_violations(kit) if not allowed(v, allow))
            unparsed: list[str] = []
            profile_venue_names(kit, unparsed)
            vs.extend(Violation(f"{HOME_TAG}venues/{n}", 1, "venue_name",
                                "the heading gives no venue name ('# <Name>, ...' or '# <Name> (...)'), so the "
                                "venue gets no rule-text checks") for n in unparsed)
    if not a.no_leaks:
        comp = home / COMPANION if home else None
        if comp and comp.exists():
            terms = companion_terms(comp.read_text(encoding="utf-8"))
            for repo, skip in ((kit, ()), (home, LEAK_SKIP)):
                lfiles = leak_files(repo, None if whole or repo == home else a.roots, skip)
                vs.extend(leak_check(repo, lfiles, terms, allow))
                vs.extend(leak_check_git(repo, lfiles, terms, allow))
                print(f"private-term check: {len(terms)} terms over {len(lfiles)} tracked files of {repo.name}", file=sys.stderr)
        else:
            print(f"note: no {COMPANION.as_posix()} in a research-home; the private-term check did not run", file=sys.stderr)
    by_rule: dict[str, int] = {}
    for v in vs:
        by_rule[v.rule] = by_rule.get(v.rule, 0) + 1
        print(f"{v.file}:{v.line}: [{v.rule}] {v.text}")
    print(f"\n{len(files)} files scanned; {len(vs)} violation(s) {json.dumps(by_rule, sort_keys=True)}")
    if a.json:
        a.json.write_text(json.dumps([asdict(v) for v in vs], indent=1, ensure_ascii=False), encoding="utf-8")
    return 1 if vs else 0


if __name__ == "__main__":
    sys.exit(main())
