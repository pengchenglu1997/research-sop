#!/usr/bin/env python3
"""Generate and check the skills' routers.

Routing has two layers (CONTRACT §1): a skill's description picks the skill, its SKILL.md
picks the units. For every skill under research-sop/skills/ that has a units/ folder:

- the route table is the Markdown table under the SKILL.md heading `## Routes`. A unit is named
  in its third column ("Units, in order") as a backticked file name with no folder
  (`readability.md`); a name with a folder (`<plugin>/rules/x.md`, `<plugin>/shared/x.md`) is
  not a unit. The route row is the one list of what a route loads: a unit lists no load of
  its own (a load it states under a condition is allowed). A skill never routes to another
  skill's unit (check_portability, rule dependency): what two skills read lives in
  research-sop/shared/.
- every unit carries a `Job:` line directly under its H1.
- every SKILL.md carries, between `<!-- report:begin -->` and `<!-- report:end -->`, the
  section "The shape" of research-sop/rules/report.md, generated; and between
  `<!-- release:begin -->` and `<!-- release:end -->` a one-line Release line naming the plugin
  version, which tools/release.py regenerates on a bump.

Usage:
  python tools/build_routes.py            # rewrite every generated block
  python tools/build_routes.py --check    # write nothing; exit 1 when a block is stale (the report
                                          # shape, the Release line), a route names a unit that
                                          # does not exist, a unit is named by no route, a unit
                                          # has no Job line or lists a load, the markers are
                                          # missing, SKILL.md cites units/<name>.md that does
                                          # not exist, a trigger phrase of the description is in
                                          # no route row, a shared/ file has no Job line or is
                                          # cited by no file, or a locator names a heading the
                                          # home template lacks
  python tools/build_routes.py --list     # print the skill catalogue (a maintainer view; no file)
  python tools/build_routes.py --kit DIR  # another kit root (the tests use a temporary one)
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kitlib  # noqa: E402

ROUTES_HEADING = re.compile(r"^## Routes\s*$", re.M)
UNIT_NAME = re.compile(r"`([a-z0-9][a-z0-9-]*\.md)`")
UNITS_PATH = re.compile(r"(?<![\w/.-])units/([a-z0-9][a-z0-9-]*\.md)")

REPORT_BEGIN, REPORT_END = "<!-- report:begin -->", "<!-- report:end -->"
RELEASE_BEGIN, RELEASE_END = "<!-- release:begin -->", "<!-- release:end -->"


def release_copy(version: str) -> str:
    """The generated Release line of every router: the plugin version it ships in, and what a session
    does when the user CLAUDE.md block it loaded at start names another (kitlib.pointer_block)."""
    return (f"**Release {version}.** If the research kit block of the user CLAUDE.md names another release, "
            "tell the researcher once to restart Claude Code, then go on with the files on disk.")


def replace_block(text: str, begin: str, end: str, body: str) -> str | None:
    """`text` with the part between the two markers replaced by `body`; None when a marker is missing."""
    if begin not in text or end not in text or text.index(begin) > text.index(end):
        return None
    head, rest = text.split(begin, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{begin}\n{body}\n{end}{tail}"


SHAPE = "## The shape"


def report_copy(plugin: Path) -> str:
    """The section "The shape" of rules/report.md, less its first line (which says the routers carry
    it), and the pointer to the rest: what a router carries so that a session ends its turn right."""
    text = (plugin / "rules" / "report.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    body = text.split(SHAPE + "\n", 1)[1]
    body = body.split("\n## ", 1)[0].strip("\n")
    body = body.split("\n", 1)[1].strip("\n") if body.startswith("Every router carries") else body
    return body + "\n\nThe rules behind the shape, and where open questions live: `<plugin>/rules/report.md`."


def job_line(text: str) -> str | None:
    """The text of the Job line directly under the H1, or None."""
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("# "):
            for nxt in lines[i + 1:]:
                if nxt.strip():
                    return nxt[len("Job:"):].strip() if nxt.startswith("Job:") else None
            return None
    return None


# a sentence that tells the session to read a file: "Read `x.md` ...", "**Read** `<plugin>/...`"
LOAD_VERB = re.compile(r"^(?:\d+\.\s+)?(?:\*\*)?(?:read|load)s?\b(?:\*\*)?", re.I)
LOAD_PATH = re.compile(r"`(?:<plugin>/[^`]+?\.md|[a-z0-9][a-z0-9-]*\.md)`")
CONDITION = re.compile(r"\b(?:when|if|where|unless|whenever)\b", re.I)


def unit_problems(units: Path) -> list[str]:
    """A unit without a Job line, and a unit that lists a load of its own: a sentence that opens
    with Read or Load, names a file, and states no condition. The route row is the one list of
    what a route loads; a unit may cite a file for a definition, or load one under a condition."""
    problems = []
    for f in sorted(units.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        if job_line(text) is None:
            problems.append(f"{f.name}: no 'Job:' line directly under its H1")
        flat = re.sub(r"```.*?```", " ", text, flags=re.S)
        for para in re.split(r"\n\s*\n|\n(?=\s*(?:\d+\.|-)\s)", flat):
            for sent in re.split(r"(?<=[.;:])\s+(?=[A-Z*])", " ".join(para.split())):
                s = sent.lstrip("-* ")
                m = LOAD_VERB.match(s)
                # the file must follow the verb closely ("Read `x.md`", "**Read** `<plugin>/...`"): a
                # file cited later in the sentence is a definition, not a load
                near = LOAD_PATH.search(s[m.end():m.end() + 40]) if m else None
                # a bare name counts only when it is a unit of this skill (`redactions.md` is an output)
                if near and not near.group(0).startswith("`<plugin>/") and not (units / near.group(0).strip("`")).exists():
                    near = None
                if near and not CONDITION.search(s):
                    problems.append(f"{f.name}: lists a load of its own (the route row names what a route reads): "
                                    f"\"{s[:90]}\"")
    return problems


def route_rows(skill_md: str) -> list[list[str]] | None:
    """The cells of each body row of the table under '## Routes'; None without the heading."""
    m = ROUTES_HEADING.search(skill_md)
    if not m:
        return None
    body = skill_md[m.end():]
    nxt = re.search(r"^## ", body, re.M)
    body = body[:nxt.start()] if nxt else body
    rows = []
    for ln in body.splitlines():
        if not ln.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", ln):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if cells and cells[0] != "Task":
            rows.append(cells)
    return rows


def route_units(skill_md: str) -> set[str] | None:
    """Unit names in the third column of the table under '## Routes'; None without the heading."""
    rows = route_rows(skill_md)
    if rows is None:
        return None
    names: set[str] = set()
    for cells in rows:
        if len(cells) >= 3:
            names |= set(UNIT_NAME.findall(cells[2]))
    return names


def _norm_phrase(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("“", '"').replace("”", '"')).strip(" .?!").lower()


def trigger_route_problems(rel: str, skill_md: str) -> list[str]:
    """Every trigger phrase of the description (each quoted phrase, and each Chinese item, as
    check_portability's trigger_twice reads them) appears in the "The user says" cell of a row of
    the Routes table: a trigger with no row leaves the session to improvise its load."""
    import check_portability  # noqa: E402  (same folder; the one reader of trigger phrases)
    blocks = check_portability.front_matter_blocks(skill_md)
    rows = route_rows(skill_md) or []
    said = [_norm_phrase(cells[1]) for cells in rows if len(cells) >= 2]
    out = []
    for _name, desc in blocks:
        for phrase, _no in check_portability.trigger_phrases(desc):
            if not any(_norm_phrase(phrase) in cell for cell in said):
                out.append(f'{rel}: the description\'s trigger "{phrase}" appears in no row of the Routes table')
    return out


def skill_problems(skill: Path, write: bool) -> list[str]:
    skill_md = skill / "SKILL.md"
    units = skill / "units"
    rel = f"{kitlib.PLUGIN}/skills/{skill.name}/SKILL.md"
    text = skill_md.read_text(encoding="utf-8")
    problems = [f"{kitlib.PLUGIN}/skills/{skill.name}/units/{p}" for p in unit_problems(units)]
    if "<!-- units:begin -->" in text:
        problems.append(f"{rel}: a units table is back (the route rows name the units; the table was removed)")
    new_text = text
    # the report shape: one home (rules/report.md), a generated copy in every router, so a session
    # that opens only the router still ends its turn in the one shape
    if REPORT_BEGIN not in new_text or REPORT_END not in new_text:
        problems.append(f"{rel}: the '{REPORT_BEGIN}' ... '{REPORT_END}' markers are missing")
    else:
        rhead, rrest = new_text.split(REPORT_BEGIN, 1)
        _, rtail = rrest.split(REPORT_END, 1)
        new_text = f"{rhead}{REPORT_BEGIN}\n{report_copy(skill.parent.parent)}\n{REPORT_END}{rtail}"
    # the release line: the version this router ships in, so a session opened before a release sees
    # that its user CLAUDE.md block names another one (tools/release.py rewrites both)
    stamped = replace_block(new_text, RELEASE_BEGIN, RELEASE_END,
                            release_copy(kitlib.plugin_version(skill.parent.parent.parent)))
    if stamped is None:
        problems.append(f"{rel}: the '{RELEASE_BEGIN}' ... '{RELEASE_END}' markers are missing")
    else:
        new_text = stamped
    if new_text != text:
        if write:
            skill_md.write_text(new_text, encoding="utf-8", newline="\n")
            print(f"wrote the generated blocks of {rel}")
        else:
            problems.append(f"{rel}: a generated block is stale (run python tools/build_routes.py)")
    have = {f.name for f in units.glob("*.md")}
    routed = route_units(text)
    if routed is None:
        problems.append(f"{rel}: no '## Routes' table")
        routed = set()
    for name in sorted(routed - have):
        problems.append(f"{rel}: a route names {name}, which is not in units/")
    for name in sorted(have - routed):
        problems.append(f"{rel}: units/{name} is named by no route")
    for name in sorted(set(UNITS_PATH.findall(text)) - have):
        problems.append(f"{rel}: cites units/{name}, which does not exist")
    problems += trigger_route_problems(rel, text)
    return problems


SHARED_CITE = re.compile(r"<plugin>/shared/([a-z0-9][a-z0-9-]*\.md)")


def shared_problems(kit: Path) -> list[str]:
    """The shared layer (research-sop/shared/, CONTRACT §1): each file carries a Job line under its H1
    like a unit, is cited by at least one router, unit or rules file, and every citation of
    <plugin>/shared/<name>.md names a file that exists."""
    plugin = kit / kitlib.PLUGIN
    shared = plugin / "shared"
    have = {f.name for f in shared.glob("*.md")} if shared.is_dir() else set()
    # a template (*-template.md) is copied whole into a project or the research-home, so it carries
    # no Job line of its own
    problems = [f"{kitlib.PLUGIN}/shared/{n}: no 'Job:' line directly under its H1"
                for n in sorted(have) if not n.endswith("-template.md")
                and job_line((shared / n).read_text(encoding="utf-8")) is None]
    cited: dict[str, set[str]] = {}
    for f in sorted(plugin.rglob("*")):
        if f.is_file() and f.suffix in (".md", ".js", ".json") and "vendor" not in f.relative_to(plugin).parts[:1]:
            for name in SHARED_CITE.findall(f.read_text(encoding="utf-8")):
                cited.setdefault(name, set()).add(f.relative_to(kit).as_posix())
    for name in sorted(set(cited) - have):
        problems.append(f"{sorted(cited[name])[0]}: cites <plugin>/shared/{name}, which does not exist")
    for name in sorted(have):
        others = {c for c in cited.get(name, set()) if not c.endswith(f"shared/{name}")}
        if not others:
            problems.append(f"{kitlib.PLUGIN}/shared/{name} is cited by no router, unit or rules file")
    return problems


# the home files a route reads by section (rules/data-homes.md, "Reading one section"), with the
# template whose headings every locator must name, and the citation form of a locator
LOCATORS = (
    ("the open questions", "research-sop/shared/home-template/open-questions.md", re.compile(r"open questions,\s+§\s*([A-Z][\w]*)")),
    ("the idea log", "research-sop/shared/home-template/idea-log.md", re.compile(r"idea log,\s+§\s*([A-Z][\w]*)")),
)


def locator_problems(kit: Path) -> list[str]:
    """Every "<file>, §<Heading>" locator of a plugin file names a heading of the home template
    (the researcher profile's sections are checked by check_portability, rule dangling_anchor)."""
    plugin = kit / kitlib.PLUGIN
    out = []
    for name, tmpl, pat in LOCATORS:
        tf = kit / tmpl
        heads = {m.group(1).strip().lower() for m in re.finditer(r"^#+\s+(.+?)\s*$",
                 tf.read_text(encoding="utf-8") if tf.exists() else "", re.M)}
        for f in sorted(plugin.rglob("*.md")):
            if "vendor" in f.relative_to(plugin).parts[:1]:
                continue
            for m in pat.finditer(f.read_text(encoding="utf-8")):
                h = m.group(1).strip().lower()
                # the locator names a heading, or the first word of one ("§Open" for "## Open")
                if not any(h == x or x.split()[0] == h for x in heads if x):
                    out.append(f"{f.relative_to(kit).as_posix()}: {name}, §{m.group(1)}: no such heading in {tmpl}")
    return out


def first_sentence(text: str) -> str:
    text = " ".join(text.split())
    m = re.search(r"(?<=[.!?])\s+(?=[A-Z\"`(])", text)
    return text[:m.start()] if m else text


def description(skill_md: str) -> str:
    """The front-matter description, folded block or one line."""
    m = re.match(r"---\n(.*?)\n---", skill_md, re.S)
    if not m:
        return ""
    lines = m.group(1).split("\n")
    for i, ln in enumerate(lines):
        if ln.startswith("description:"):
            rest = ln[len("description:"):].strip()
            if rest.startswith(">") or rest.startswith("|"):
                body = []
                for nxt in lines[i + 1:]:
                    if nxt.startswith(" ") or not nxt.strip():
                        body.append(nxt.strip())
                    else:
                        break
                return " ".join(b for b in body if b)
            return rest.strip("\"'")
    return ""


def route_tasks(skill_md: str) -> list[str]:
    m = ROUTES_HEADING.search(skill_md)
    if not m:
        return []
    body = skill_md[m.end():]
    nxt = re.search(r"^## ", body, re.M)
    body = body[:nxt.start()] if nxt else body
    tasks = []
    for ln in body.splitlines():
        if not ln.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", ln):
            continue
        cell = ln.strip().strip("|").split("|")[0].strip()
        if cell and cell != "Task":
            tasks.append(cell)
    return tasks


def catalogue(kit: Path) -> str:
    """The skill catalogue, printed by --list: a maintainer view, kept in no file."""
    import ast
    out = ["# Skill catalogue (tools/build_routes.py --list)", "", "## Skills of the plugin", ""]
    for d in sorted(p for p in (kit / kitlib.PLUGIN / "skills").glob("*") if (p / "SKILL.md").exists()):
        text = (d / "SKILL.md").read_text(encoding="utf-8")
        units = sorted((d / "units").glob("*.md")) if (d / "units").is_dir() else []
        words = sum(len(u.read_text(encoding="utf-8").split()) for u in units)
        out += [f"### `{d.name}`", "", first_sentence(description(text)), "",
                f"- Router: `<plugin>/skills/{d.name}/SKILL.md`; {len(units)} unit{'s' if len(units) != 1 else ''}, {words:,} words.",
                "- Routes: " + ("; ".join(route_tasks(text)) or "none") + ".", ""]
    user = sorted(p for p in (kit / "user-skills").glob("*") if (p / "SKILL.md").exists())
    if user:
        out += ["## User-level skills of the kit", "",
                "Delivered to every project, outside the plugin; a research skill invokes one by its plain name.", ""]
        for d in user:
            out += [f"### `{d.name}`", "", first_sentence(description((d / "SKILL.md").read_text(encoding="utf-8"))), ""]
    out += ["## Scripts", "", "Each is run as `python \"<plugin>/scripts/<name>.py\"`.", "",
            "| Script | Does |", "|---|---|"]
    for f in sorted((kit / kitlib.PLUGIN / "scripts").glob("*.py")):
        doc = ast.get_docstring(ast.parse(f.read_text(encoding="utf-8"))) or "(no docstring)"
        out.append(f"| `{f.name}` | {first_sentence(doc.split(chr(10) + chr(10))[0]).replace('|', '/')} |")
    out += ["", "## Workflows", "", "Each runs through the Workflow tool; its folder's `README.md` gives the run order "
            "and the args.", "", "| Workflow | Does |", "|---|---|"]
    for f in sorted((kit / kitlib.PLUGIN / "skills").glob("*/workflows/*.js")):
        m = re.search(r"description:\s*(['\"])(.*?)(?<!\\)\1", f.read_text(encoding="utf-8"), re.S)
        doc = first_sentence(m.group(2)) if m else "(no description)"
        out.append(f"| `<plugin>/skills/{f.parent.parent.name}/workflows/{f.name}` | {doc.replace('|', '/')} |")
    return "\n".join(out) + "\n"


def regenerate(kit: Path) -> list[str]:
    """Rewrite every router's generated blocks (tools/release.py calls it after the version bump, so
    each Release line names the new version); the kit-relative paths of the routers it changed."""
    changed = []
    for skill in sorted(d for d in (kit / kitlib.PLUGIN / "skills").glob("*") if (d / "units").is_dir()):
        before = (skill / "SKILL.md").read_bytes()
        skill_problems(skill, write=True)
        if (skill / "SKILL.md").read_bytes() != before:
            changed.append((skill / "SKILL.md").relative_to(kit).as_posix())
    return changed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kit", type=Path, default=HERE.parent)
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 on any problem")
    ap.add_argument("--list", action="store_true", help="print the skill catalogue and exit")
    a = ap.parse_args()
    try:  # trigger phrases are often Chinese: print UTF-8 whatever the console's code page
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    if a.list:
        print(catalogue(a.kit), end="")
        return 0
    skills = sorted(d for d in (a.kit / kitlib.PLUGIN / "skills").glob("*") if (d / "units").is_dir())
    problems: list[str] = []
    for skill in skills:
        problems += skill_problems(skill, write=not a.check)
    problems += shared_problems(a.kit)
    problems += locator_problems(a.kit)
    for p in problems:
        print(p)
    n_units = sum(len(list((s / "units").glob("*.md"))) for s in skills)
    print(f"build_routes: {len(skills)} skill(s) with units, {n_units} unit(s), {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
