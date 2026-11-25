"""The External-systems rules of check_portability.py: connector_id and unknown_system."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_portability as cp  # noqa: E402

SYSTEMS = """# External systems

Lead text.

| Id | System | Reached by | Rights | Fallback when absent |
|---|---|---|---|---|
| X-MAIL | email | MCP | read | paste |
|X-WEB| web | tools | read | unverified |
| X-S3 | a store | CLI | read | none |

- Rules for these rows: none.
"""


def make_kit(tmp_path: Path, systems: str | None = SYSTEMS, crlf: bool = False) -> Path:
    """A kit whose rules/external-systems.md holds `systems` (None: no such file)."""
    kit = tmp_path / "kit"
    (kit / "research-sop" / "skills" / "demo").mkdir(parents=True)
    (kit / "research-sop" / "rules").mkdir(parents=True)
    if systems is not None:
        text = systems.replace("\n", "\r\n") if crlf else systems
        (kit / cp.SYSTEMS_FILE).write_bytes(text.encode("utf-8"))
    cp.system_ids.cache_clear()
    return kit


def lint(kit: Path, body: str):
    f = kit / "research-sop" / "skills" / "demo" / "SKILL.md"
    f.write_text(body, encoding="utf-8")
    return {(v.line, v.rule) for v in cp.lint_file(kit, f, [], [])}


class SystemIds(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.tmp_path = Path(d.name)

    def test_system_ids_are_the_rows_of_the_rules_file(self):
        tmp_path = self.tmp_path
        kit = make_kit(tmp_path)
        assert cp.system_ids(kit) == frozenset({"X-MAIL", "X-WEB", "X-S3"})


    def test_system_ids_crlf_and_absent(self):
        tmp_path = self.tmp_path
        kit = make_kit(tmp_path, crlf=True)
        assert "X-MAIL" in cp.system_ids(kit)
        kit2 = make_kit(tmp_path / "b", systems=None)
        assert cp.system_ids(kit2) == frozenset()


    def test_unknown_system_on_every_line(self):
        tmp_path = self.tmp_path
        kit = make_kit(tmp_path)
        got = lint(kit, "\n".join([
            "Read the letter (external systems X-MAIL).",            # 1 known
            "Store it in X-S3.",                                 # 2 known, with a digit
            "Fetch it from X-DRIVE.",                            # 3 unknown
            "- Example (Some project, 2026): it sat in X-DRIVE.",  # 4 unknown, example line
            "Provenance: read from X-OUTSIDE.",                  # 5 unknown, provenance line
            "An X-Api-Key header and an X-ray.",                 # 6 not an id
        ]))
        unknown = {ln for ln, r in got if r == "unknown_system"}
        assert unknown == {3, 4, 5}


    def test_connector_id_forms_and_exemptions(self):
        tmp_path = self.tmp_path
        kit = make_kit(tmp_path)
        got = lint(kit, "\n".join([
            "Search with mcp__zotero__zotero_search_items.",                       # 1
            "Or MCP\\_\\_gmail\\_\\_get_thread.",                                   # 2 escaped, upper-case
            "The server 3F2A1B4C-5D6E-4F70-8A9B-0C1D2E3F4A5B holds it.",          # 3 upper-case UUID
            "",
            "- Example (Some project, 2026): through mcp__gmail__get_thread.",    # 5 example: still caught
            "",
            "Provenance: read through mcp__zotero__zotero_get_item_metadata.",    # 7 provenance: exempt
            "",
            "## History",
            "| 2026-11-17 | read through mcp__gmail__get_thread |",                # 10 history: exempt
            "",
            "## Next",
            "A sha256 0123456789abcdef0123456789abcdef is a hash, not an id.",    # 13 hyphenless hex
        ]))
        connector = {ln for ln, r in got if r == "connector_id"}
        assert connector == {1, 2, 3, 5}

if __name__ == "__main__":
    unittest.main()
