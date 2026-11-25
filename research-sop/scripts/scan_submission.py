#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Anonymization + secrets scan for a submission package.

Usage:
  python scan_submission.py <file-or-folder> [--authors "A,B"] [--org "X;Y"] [--no-secrets]

Reads text files by extension (.md .txt .tex .bib .csv .tsv .json .jsonl .ipynb .py .r
.rmd .qmd .sql .sh .ps1 .bat .log .html .xml .yml .toml .cff and more), any other file
that decodes as text, .docx (body, notes, headers, footers, comments, tracked deletions
and hyperlink targets; each paragraph is rebuilt from its text runs, so a name split
across runs is still found), .pdf (text layer and metadata) and .zip archives, whose
members are opened recursively in memory up to MAX_DEPTH levels (Office files other than
.docx are read as archives too). Text is decoded by its BOM (UTF-8, UTF-16, UTF-32), else
as UTF-8, else as UTF-16 or UTF-32 by their NUL pattern (what PowerShell's `>` and
Notepad's "Unicode" write); a text file that no decoding reads cleanly is UNSCANNED,
never CLEAN. Reports, with locations:
  * author names / initials and organisations, in the text and in file and member names
  * self-citation phrasing ("our previous work", "we previously", "our prior")
  * repository / dataset URLs that look personal (github.com/<user>, osf.io, zenodo, drive)
  * acknowledgment / funding lines
  * user and account paths (/home/<user>, /Users/<user>, C:\\Users\\<user>, /gscratch/<account>,
    /mmfs1/<account>) and user@host forms (a cluster login, an e-mail): "user path" findings
    to check by hand, since the account name is usually not an author name. Pass cluster
    and account names in --authors as well when the package holds logs.
  * docx / pdf metadata (author, last modified by, company), and docx tracked-change and
    comment authors
  * credential patterns (api_key, sk-, AKIA, token=, password, .env, *_key.json, *.pem)
A file it cannot read (an unparseable or encrypted PDF, a PDF without a text layer, a
corrupt archive, an archive format it does not open, an archive nested too deep, a text
file in no readable encoding) is an UNSCANNED finding. Binary files it does not read
(images, data files) and the folders it does not enter (.git, .venv, node_modules,
__pycache__) are printed as a SKIPPED list. Either way the package is not clean until each
such item is checked another way or removed. A target in which nothing could be scanned is
not clean either.
Exit code: 2 if anything is UNSCANNED or SKIPPED or nothing was scanned, else 1 if any
finding, else 0. Requires pypdf.
"""
import argparse
import codecs
import io
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath

try:
    from pypdf import PdfReader
except ImportError:  # checked in main(), so the module can still be imported
    PdfReader = None

TEXT_EXT = {
    ".md", ".txt", ".tex", ".bib", ".csv", ".json", ".py", ".r", ".yml", ".yaml", ".toml", ".cfg", ".ini",
    ".log", ".sh", ".ipynb", ".html", ".htm", ".xml", ".tsv", ".jsonl", ".rmd", ".qmd", ".sql", ".ps1",
    ".bat", ".cff", ".svg", ".rst", ".js", ".do", ".sas", ".jl", ".cls", ".sty", ".bst", ".cmd", ".env",
    ".out", ".err", ".rels",
}
ZIP_EXT = {".zip", ".xlsx", ".pptx", ".odt", ".ods", ".odp", ".epub"}
UNOPENED_ARCHIVES = {".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar", ".zst", ".lz", ".z"}
SKIP_DIRS = (".git", ".venv", "node_modules", "__pycache__")
MAX_DEPTH = 5  # archives inside archives
SELF_CITE = re.compile(r"\b(our (previous|prior|earlier|own) (work|paper|study|analysis)|we (previously|earlier) (showed|found|reported|proposed)|in our (previous|prior) (work|paper))\b", re.I)
ACK = re.compile(r"^\s*(acknowledg|funding|this work was supported|we thank)", re.I | re.M)
PERSONAL_URL = re.compile(r"(github\.com/[^/\s]+|gitlab\.com/[^/\s]+|osf\.io/|zenodo\.org/|drive\.google\.com|dropbox\.com|bitbucket\.org/[^/\s]+)", re.I)
SECRET = re.compile(r"(api[_-]?key\s*[=:]\s*['\"]?[A-Za-z0-9_\-]{12,}|\bsk-[A-Za-z0-9]{16,}|\bAKIA[0-9A-Z]{16}\b|token\s*[=:]\s*['\"]?[A-Za-z0-9_\-]{16,}|password\s*[=:]\s*\S+|-----BEGIN (RSA |EC )?PRIVATE KEY-----)", re.I)
SECRET_FILES = re.compile(r"(\.env$|_key\.json$|\.pem$|credentials|secret)", re.I)
# a user's or an account's folder, and a user@host form (cluster login, e-mail)
USER_PATH = re.compile(r"(?:/home|/Users|[A-Za-z]:[\\/]Users|/gscratch|/mmfs\d+)[\\/]([\w.-]+)")
USER_HOST = re.compile(r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+(?![\w.-])")
DOCX_PARTS = re.compile(r"^word/(document|footnotes|endnotes|comments|header\d*|footer\d*)\.xml$")
DOCX_RELS = re.compile(r"^word/_rels/[^/]+\.rels$")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
BOMS = ((codecs.BOM_UTF32_LE, "utf-32-le"), (codecs.BOM_UTF32_BE, "utf-32-be"), (codecs.BOM_UTF8, "utf-8-sig"),
        (codecs.BOM_UTF16_LE, "utf-16-le"), (codecs.BOM_UTF16_BE, "utf-16-be"))  # UTF-32 LE before UTF-16 LE
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0e-\x1f\x7f-\x9f]")


def ext_of(name):
    return PurePosixPath(name).suffix.lower()


def _clean_text(s: str) -> bool:
    """No NUL, few replacement characters and few control characters in the first 8192."""
    head = s[:8192]
    if "\x00" in head or head.count("�") > 20:
        return False
    return len(_CONTROL.findall(head)) <= max(4, len(head) // 200)


def _sniff_wide(data: bytes) -> str | None:
    """utf-16-le/-be or utf-32-le/-be from the NUL pattern of BOM-less, mostly ASCII text."""
    head = data[:8192]
    n = len(head)
    if n < 4:
        return None
    pos = [0, 0, 0, 0]
    for i, b in enumerate(head):
        if b == 0:
            pos[i % 4] += 1
    q = max(n // 4, 1)
    share = [p / q for p in pos]
    if share[1] > 0.7 and share[2] > 0.7 and share[3] > 0.7 and share[0] < 0.2:
        return "utf-32-le"
    if share[0] > 0.7 and share[1] > 0.7 and share[2] > 0.7 and share[3] < 0.2:
        return "utf-32-be"
    half = max(n // 2, 1)
    odd, even = (pos[1] + pos[3]) / half, (pos[0] + pos[2]) / half
    if odd > 0.5 and even < 0.15:
        return "utf-16-le"
    if even > 0.5 and odd < 0.15:
        return "utf-16-be"
    return None


def decode_text(data: bytes) -> tuple:
    """(text, encoding) or (None, why not): a BOM decides; else UTF-8; else UTF-16 or
    UTF-32 by their NUL pattern; else UTF-8 with a few replacement characters. A result
    holding NUL or control characters is never accepted, so a UTF-16 file cannot pass as
    UTF-8 with every other character a NUL."""
    for bom, enc in BOMS:
        if data.startswith(bom):
            try:
                s = data[len(bom):].decode(enc)
            except UnicodeDecodeError:
                return None, "%s BOM, but the bytes do not decode as %s" % (enc, enc)
            return (s, enc) if _clean_text(s) else (None, "%s text with NUL or control characters" % enc)
    try:
        s = data.decode("utf-8")
        if _clean_text(s):
            return s, "utf-8"
    except UnicodeDecodeError:
        s = None
    wide = _sniff_wide(data)
    if wide:
        try:
            w = data.decode(wide)
            if _clean_text(w):
                return w, wide
        except UnicodeDecodeError:
            pass
    if s is not None:
        return None, "decodes as UTF-8 only with NUL or control characters (UTF-16/32 in no recognisable pattern, or binary)"
    r = data.decode("utf-8", errors="replace")
    if _clean_text(r):
        return r, "utf-8 (with replacement characters)"
    return None, "not UTF-8, UTF-16 or UTF-32 text"


def name_tokens(s):
    """Lower-case word pieces of a path: separators, digits and camelCase split it."""
    return [t.lower() for t in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+", s)]


def docx_part_lines(xml_bytes) -> tuple[list[str], set]:
    """One line per paragraph of a WordprocessingML part, its text runs joined without
    separators (tabs and breaks become spaces), plus every w:author value."""
    root = ET.fromstring(xml_bytes)
    lines: list[str] = []
    authors = {el.get(W + "author") for el in root.iter() if el.get(W + "author")}

    def walk(el, buf):
        if el.tag == W + "p":
            mine: list[str] = []
            for ch in el:
                walk(ch, mine)
            lines.append(re.sub(r"\s+", " ", "".join(mine)).strip())
            return
        if el.tag in (W + "t", W + "delText", W + "instrText") and el.text:
            buf.append(el.text)
        elif el.tag in (W + "tab", W + "br", W + "cr"):
            buf.append(" ")
        for ch in el:
            walk(ch, buf)

    rest: list[str] = []
    walk(root, rest)
    if rest:
        lines.append("".join(rest))
    return lines, {a for a in authors if a.strip()}


class Scan:
    def __init__(self, names, orgs, secrets):
        self.names = [n for n in names if n]
        self.orgs = [o for o in orgs if o]
        self.secrets = secrets
        self.findings = []   # (location, line, label, snippet)
        self.unscanned = []  # (location, reason)
        self.skipped = []    # (location, reason)
        self.scanned = 0
        self.text_pats = (
            [(re.compile(r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(n), re.I), "author name") for n in self.names]
            + [(re.compile(re.escape(o), re.I), "organisation") for o in self.orgs]
            + [(SELF_CITE, "self-citation phrasing"), (PERSONAL_URL, "personal repo/dataset URL"),
               (USER_PATH, "user path: check by hand"), (USER_HOST, "user path: check by hand")]
            + ([(SECRET, "credential pattern")] if secrets else []))

    # -- names of files and archive members
    def check_name(self, loc, rel):
        toks = name_tokens(rel)
        for label, needles in (("author name in file name", self.names), ("organisation in file name", self.orgs)):
            for needle in needles:
                nt = name_tokens(needle)
                if nt and any(toks[i:i + len(nt)] == nt for i in range(len(toks) - len(nt) + 1)):
                    self.findings.append((loc, 0, label, rel[-80:]))
        base = PurePosixPath(rel).name
        if self.secrets and SECRET_FILES.search(base):
            self.findings.append((loc, 0, "secret-looking file name", base))

    # -- text
    def scan_lines(self, loc, lines):
        for i, line in enumerate(lines, 1):
            for pat, label in self.text_pats:
                for m in pat.finditer(line):
                    self.findings.append((loc, i, label, m.group(0)[:80]))
            if ACK.search(line):
                self.findings.append((loc, i, "acknowledgment/funding line", line.strip()[:80]))

    def metadata(self, loc, meta):
        for k, v in meta.items():
            self.findings.append((loc, 0, "metadata:" + k, str(v)[:80]))

    # -- one file or archive member, given its bytes
    def scan_blob(self, loc, rel, data, depth=0):
        self.check_name(loc, rel)
        ext = ext_of(rel)
        if ext == ".docx":
            return self.scan_docx(loc, data)
        if ext in ZIP_EXT:
            return self.scan_zip(loc, rel, data, depth)
        if ext in UNOPENED_ARCHIVES:
            self.unscanned.append((loc, "archive format not opened; unpack it and scan the folder"))
            return
        if ext == ".pdf":
            return self.scan_pdf(loc, data)
        text, how = decode_text(data)
        if text is None:
            if ext in TEXT_EXT:
                self.unscanned.append((loc, "text file not decoded (%s); convert it to UTF-8 or check it by hand"
                                       % how))
            else:
                self.skipped.append((loc, "binary file, not read"))
            return
        self.scanned += 1
        self.scan_lines(loc, text.splitlines())

    def scan_zip(self, loc, rel, data, depth=0):
        if depth >= MAX_DEPTH:
            self.unscanned.append((loc, "archive nested more than %d levels deep; unpack it and scan the folder"
                                   % MAX_DEPTH))
            return
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                meta = office_metadata(z)
                if meta:
                    self.metadata(loc, meta)
                for info in z.infolist():
                    if info.is_dir():
                        continue
                    mloc = "%s!/%s" % (loc, info.filename)
                    try:
                        blob = z.read(info)
                    except Exception as e:  # encrypted or damaged member
                        self.check_name(mloc, rel + "/" + info.filename)
                        self.unscanned.append((mloc, "archive member unreadable: %s" % e))
                        continue
                    self.scan_blob(mloc, rel + "/" + info.filename, blob, depth + 1)
            self.scanned += 1
        except Exception as e:
            self.unscanned.append((loc, "archive unreadable: %s" % e))

    def scan_docx(self, loc, data):
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                names = z.namelist()
                parts = [n for n in names if DOCX_PARTS.match(n)]
                if "word/document.xml" not in parts:
                    raise ValueError("no word/document.xml")
                lines, authors = [], set()
                for part in parts:
                    got, who = docx_part_lines(z.read(part))
                    lines += got
                    authors |= who
                # hyperlink targets live in the relationship parts, not in the text
                for part in (n for n in names if DOCX_RELS.match(n)):
                    rels = ET.fromstring(z.read(part))
                    lines += [el.get("Target") for el in rels.iter() if el.get("TargetMode") == "External"
                              and el.get("Target")]
                meta = office_metadata(z)
        except Exception as e:
            self.unscanned.append((loc, "docx unreadable: %s" % e))
            return
        self.scanned += 1
        self.scan_lines(loc, lines)
        self.metadata(loc, meta)
        for a in sorted(authors):
            self.findings.append((loc, 0, "docx tracked-change or comment author", a[:80]))

    def scan_pdf(self, loc, data):
        try:
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted and not reader.decrypt(""):
                raise ValueError("encrypted")
            text = "\n".join((p.extract_text() or "") for p in reader.pages)
            md = reader.metadata or {}
            meta = {k.strip("/"): str(v) for k, v in md.items()
                    if v and k.strip("/") in ("Author", "Creator", "Producer", "Title", "Subject")}
        except Exception as e:
            self.unscanned.append((loc, "pdf unreadable: %s" % str(e)[:120]))
            return
        if not text.strip():
            self.unscanned.append((loc, "pdf has no text layer; OCR it or check it by hand"))
            self.metadata(loc, meta)
            return
        self.scanned += 1
        self.scan_lines(loc, text.splitlines())
        self.metadata(loc, meta)


def office_metadata(z):
    names = z.namelist()
    if "docProps/core.xml" not in names:
        return {}
    core = z.read("docProps/core.xml").decode("utf-8", "replace")
    app = z.read("docProps/app.xml").decode("utf-8", "replace") if "docProps/app.xml" in names else ""
    out = {}
    for tag in ("creator", "lastModifiedBy", "description", "subject", "title"):
        m = re.search(r"<[^>]*%s[^>]*>([^<]*)<" % tag, core)
        if m and m.group(1).strip():
            out[tag] = m.group(1).strip()
    m = re.search(r"<Company>([^<]*)</Company>", app)
    if m and m.group(1).strip():
        out["Company"] = m.group(1).strip()
    return out


def collect(target: Path, scan: Scan) -> list[tuple[Path, str]]:
    """(path, relative name) of every file to read; excluded folders go to scan.skipped."""
    base = target.name or str(target)
    if not target.is_dir():
        return [(target, base)]
    files = []

    def walk(folder: Path):
        for p in sorted(folder.iterdir()):
            rel = (PurePosixPath(base) / p.relative_to(target).as_posix()).as_posix()
            if p.is_dir():
                if p.name in SKIP_DIRS:
                    scan.check_name(str(p), rel)
                    scan.skipped.append((str(p), "folder not entered (%s); remove it from the package or "
                                                 "scan it on its own" % p.name))
                    continue
                walk(p)
            else:
                files.append((p, rel))

    walk(target)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--authors", default="", help="comma-separated names (surnames are enough)")
    ap.add_argument("--org", default="", help="semicolon-separated organisation strings")
    ap.add_argument("--no-secrets", action="store_true")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if PdfReader is None:
        print("ERROR: pypdf is required (pip install pypdf); nothing was scanned.")
        return 2
    names = [n.strip() for n in a.authors.split(",") if n.strip()]
    orgs = [o.strip() for o in a.org.split(";") if o.strip()]
    if not names:
        print("WARNING: --authors is empty, so author names were not checked.")
    scan = Scan(names, orgs, not a.no_secrets)
    target = Path(a.target).resolve()
    for path, rel in collect(target, scan):
        try:
            data = path.read_bytes()
        except Exception as e:
            scan.check_name(str(path), rel)
            scan.unscanned.append((str(path), "cannot open: %s" % e))
            continue
        scan.scan_blob(str(path), rel, data)

    if scan.skipped:
        print("SKIPPED (not read; check by hand or remove): %d" % len(scan.skipped))
        for loc, why in scan.skipped:
            print("  %s  (%s)" % (loc, why))
    findings = scan.findings + [(loc, 0, "UNSCANNED", why) for loc, why in scan.unscanned]
    if findings:
        print("%d findings; %d files scanned, %d unscanned, %d skipped" % (
            len(findings), scan.scanned, len(scan.unscanned), len(scan.skipped)))
        for path, line, label, snippet in findings:
            loc = "%s:%d" % (path, line) if line else path
            print("  [%s] %s  ->  %s" % (label, loc, snippet))
    if scan.unscanned or scan.skipped:
        print("NOT CLEAN: %d item(s) unscanned and %d skipped; check each another way or remove it "
              "from the package." % (len(scan.unscanned), len(scan.skipped)))
        return 2
    if scan.scanned == 0:
        print("NOT CLEAN: nothing scanned in %s (an empty folder or a wrong path)." % target)
        return 2
    if findings:
        return 1
    print("CLEAN: no anonymization or secrets findings in %d scanned files" % scan.scanned)
    return 0


if __name__ == "__main__":
    sys.exit(main())
