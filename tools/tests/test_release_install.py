"""release.py's checkout check, version commit and CLI step; the release export in kitlib;
install.py against a temporary kit and home; check_sync on the result; and the discovery rule
for this folder (CONTRACT §4)."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import install  # noqa: E402
import kitlib  # noqa: E402
import release  # noqa: E402

RULES = "# Rules\n\n## The text\n\n```markdown\n# Red lines (every project)\n1. No fabricated data.\n```\n"


def git(cwd, *a):
    return subprocess.run(["git", "-c", "core.fscache=false", "-c", "user.name=t", "-c",
                           "user.email=t@example.invalid", *a], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout


def fake_kit(root: Path) -> Path:
    """A minimal committed kit, so the tools run against a temporary home and never touch the
    real kit or the real ~/.claude."""
    (root / "tools").mkdir(parents=True)
    for n in ("install.py", "check_sync.py", "kitlib.py", "release.py", "user-claude-md.md"):
        shutil.copy(TOOLS / n, root / "tools" / n)
    (root / ".claude-plugin").mkdir()
    (root / ".claude-plugin" / "marketplace.json").write_text('{"name": "m"}\n', encoding="utf-8", newline="\n")
    rs = root / kitlib.PLUGIN
    (rs / ".claude-plugin").mkdir(parents=True)
    shutil.copytree(TOOLS.parent / kitlib.PLUGIN / "shared" / "home-template", rs / "shared" / "home-template")
    (rs / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": kitlib.PLUGIN, "version": "0.0.1"}) + "\n",
                                                       encoding="utf-8", newline="\n")
    (rs / "rules").mkdir()
    (rs / "rules" / "red-lines.md").write_text(RULES, encoding="utf-8", newline="\n")
    (rs / "skills" / "sop" / "templates").mkdir(parents=True)
    for n in ("researcher.md", "preferences.md"):
        (rs / "skills" / "sop" / "templates" / n).write_text(f"# {n}\n", encoding="utf-8", newline="\n")
    (root / kitlib.USER_SKILLS / "demo" / "scripts").mkdir(parents=True)
    (root / kitlib.USER_SKILLS / "demo" / "SKILL.md").write_text("# demo\n", encoding="utf-8", newline="\n")
    (root / kitlib.USER_SKILLS / "demo" / "scripts" / "run.py").write_text("print(1)\n", encoding="utf-8", newline="\n")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "first")
    return root


class TempKit(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name).resolve()
        self.kit = fake_kit(self.root / "kit")
        self.home = self.root / "user"
        self.rh = self.root / "research-home"

    def run_tool(self, name, *args):
        return subprocess.run([sys.executable, str(self.kit / "tools" / name), *args],
                              capture_output=True, text=True, encoding="utf-8", errors="replace")


class Checkout(TempKit):
    def test_a_clean_main_checkout_passes_and_untracked_files_are_named(self):
        (self.kit / "scratch.txt").write_text("x\n", encoding="utf-8")
        problems, untracked = release.checkout_problems(self.kit)
        self.assertEqual(problems, [])
        self.assertEqual(untracked, ["scratch.txt"])

    def test_an_uncommitted_tracked_change_refuses(self):
        (self.kit / kitlib.PLUGIN / "rules" / "red-lines.md").write_text("edited\n", encoding="utf-8")
        problems, _ = release.checkout_problems(self.kit)
        self.assertEqual(len(problems), 1)
        self.assertIn("red-lines.md", problems[0])

    def test_an_untracked_file_under_what_a_release_ships_refuses(self):
        # the lint and the route check read the working tree, the export reads the commit
        for rel in (f"{kitlib.PLUGIN}/rules/new-rule.md", f"{kitlib.USER_SKILLS}/demo/extra.md",
                    f"{kitlib.PLUGIN}/shared/new-folder/unit.md"):
            f = self.kit / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("x\n", encoding="utf-8")
            problems, untracked = release.checkout_problems(self.kit)
            self.assertEqual(len(problems), 1, problems)
            self.assertIn("untracked", problems[0])
            self.assertEqual(untracked, [])
            f.unlink()

    def test_the_version_commit_regenerates_the_release_lines(self):
        skill = self.kit / kitlib.PLUGIN / "skills" / "demo"
        (skill / "units").mkdir(parents=True)
        (skill / "units" / "a.md").write_text("# A\n\nJob: a.\n", encoding="utf-8", newline="\n")
        (skill / "SKILL.md").write_text("---\nname: demo\ndescription: d.\n---\n\n<!-- release:begin -->\n"
                                        "<!-- release:end -->\n\n## Routes\n\n| Task | The user says | Units, in order | Scripts |\n"
                                        "|---|---|---|---|\n| A | a | `a.md` | |\n\n<!-- units:begin -->\n<!-- units:end -->\n",
                                        encoding="utf-8", newline="\n")
        git(self.kit, "add", "-A")
        git(self.kit, "commit", "-q", "-m", "a router")
        self.assertEqual(release.commit_version(self.kit, "0.0.2"), 0)
        self.assertIn("**Release 0.0.2.**", (skill / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(sorted(git(self.kit, "show", "--name-only", "--format=").split()),
                         sorted([release.PLUGIN_JSON, f"{kitlib.PLUGIN}/skills/demo/SKILL.md"]))
        self.assertEqual(git(self.kit, "status", "--porcelain").strip(), "")

    def test_another_branch_and_a_plain_folder_refuse(self):
        git(self.kit, "checkout", "-q", "-b", "side")
        self.assertIn("not main", release.checkout_problems(self.kit)[0][0])
        plain = self.root / "plain"
        plain.mkdir()
        self.assertEqual(release.checkout_problems(plain)[0], ["not a git checkout"])

    def test_the_version_is_committed_alone(self):
        self.assertEqual(release.commit_version(self.kit, "0.0.2"), 0)
        self.assertEqual(kitlib.plugin_version(self.kit), "0.0.2")
        self.assertEqual(git(self.kit, "log", "-1", "--format=%s").strip(), f"release {kitlib.PLUGIN} 0.0.2")
        self.assertEqual(git(self.kit, "show", "--name-only", "--format=").split(), [release.PLUGIN_JSON])
        head = git(self.kit, "rev-parse", "HEAD")
        self.assertEqual(release.commit_version(self.kit, "0.0.2"), 0)  # same version: nothing to commit
        self.assertEqual(git(self.kit, "rev-parse", "HEAD"), head)
        self.assertEqual(release.bump("0.6.44", "patch"), "0.6.45")
        self.assertEqual(release.bump("0.6.44", "minor"), "0.7.0")


class ReleaseFolder(TempKit):
    def test_the_export_is_the_commit_not_the_working_tree(self):
        rules = self.kit / kitlib.PLUGIN / "rules" / "red-lines.md"
        rules.write_text("uncommitted edit\n", encoding="utf-8")
        (self.kit / "tools" / "extra.py").write_text("x\n", encoding="utf-8")
        dest = self.root / "rel"
        kitlib.export_release(self.kit, dest)
        self.assertEqual((dest / kitlib.PLUGIN / "rules" / "red-lines.md").read_text(encoding="utf-8"), RULES)
        self.assertFalse((dest / "tools").exists())  # only the plugin and the marketplace manifest travel
        self.assertTrue((dest / ".claude-plugin" / "marketplace.json").is_file())
        self.assertEqual(kitlib.release_commit(dest), git(self.kit, "rev-parse", "HEAD").strip())
        self.assertEqual(kitlib.release_diff(self.kit, dest), [])

    def test_a_file_the_commit_dropped_leaves_and_a_hand_edit_is_seen(self):
        dest = self.root / "rel"
        kitlib.export_release(self.kit, dest)
        git(self.kit, "rm", "-q", f"{kitlib.PLUGIN}/skills/sop/templates/preferences.md")
        git(self.kit, "commit", "-q", "-m", "drop")
        self.assertEqual(len(kitlib.release_diff(self.kit, dest)), 1)
        kitlib.export_release(self.kit, dest)
        self.assertFalse((dest / kitlib.PLUGIN / "skills" / "sop" / "templates" / "preferences.md").exists())
        self.assertEqual(kitlib.release_diff(self.kit, dest), [])
        (dest / kitlib.PLUGIN / "rules" / "red-lines.md").write_text("edited in place\n", encoding="utf-8")
        (dest / kitlib.PLUGIN / "rules" / "stray.md").write_text("x\n", encoding="utf-8")
        self.assertEqual(len(kitlib.release_diff(self.kit, dest)), 2)

    def test_a_folder_without_a_stamp_names_no_commit(self):
        self.assertIsNone(kitlib.release_commit(self.root / "nowhere"))


class Install(TempKit):
    def install(self, *extra):
        return self.run_tool("install.py", "--home", str(self.home), "--research-home", str(self.rh), "--no-cli", *extra)

    def test_fresh_install_seeds_the_home_writes_the_pointers_and_passes_check_sync(self):
        p = self.install()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        cd = self.home / ".claude"
        self.assertEqual(kitlib.kit_root(self.home).resolve(), self.kit.resolve())
        self.assertEqual(kitlib.research_home(self.home).resolve(), self.rh.resolve())
        for n in ("researcher.md", "preferences.md", "idea-log.md", "inspiration-index.md", "README.md",
                  ".gitignore", "private/README.md", "venues/forms.md"):
            self.assertTrue((self.rh / n).is_file(), n)
        for d in kitlib.HOME_FOLDERS:
            self.assertTrue((self.rh / d).is_dir(), d)
        self.assertFalse((self.rh / "private" / "researcher-private.md").exists())  # never seeded
        self.assertEqual(subprocess.run(["git", "-C", str(self.rh), "check-ignore", "-q", "private/x.md"]).returncode, 0)
        self.assertEqual(kitlib.release_diff(self.kit, cd / kitlib.RELEASE_DIR), [])
        text = (cd / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("# Research kit pointers", text)
        self.assertIn("# Red lines (every project)", text)
        self.assertEqual(kitlib.hook_problems(json.loads((cd / "settings.json").read_text(encoding="utf-8")), self.kit), [])
        self.assertIn("0 fail", p.stdout)

    def test_a_second_install_overwrites_no_data_and_appends_nothing(self):
        self.assertEqual(self.install().returncode, 0)
        (self.rh / "researcher.md").write_text("my profile\n", encoding="utf-8")
        claude_md = (self.home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
        p = self.install()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual((self.rh / "researcher.md").read_text(encoding="utf-8"), "my profile\n")
        self.assertEqual((self.home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8"), claude_md)
        # with no --research-home the pointer already written is used
        p = self.run_tool("install.py", "--home", str(self.home), "--no-cli")
        self.assertEqual(kitlib.research_home(self.home).resolve(), self.rh.resolve())

    def test_the_pointer_block_names_the_release_and_follows_each_release(self):
        self.assertEqual(self.install().returncode, 0)
        cd = self.home / ".claude"
        cm = cd / "CLAUDE.md"
        self.assertIn(kitlib.RELEASE_LINE.format(version="0.0.1"), cm.read_text(encoding="utf-8"))
        # what tools/release.py does after the export: the block's release line is rewritten in place
        self.assertIn("1 regenerated", install.ensure_claude_md(cd, False, "0.0.2", self.kit))
        text = cm.read_text(encoding="utf-8")
        self.assertIn(kitlib.RELEASE_LINE.format(version="0.0.2"), text)
        self.assertNotIn("release 0.0.1", text)
        self.assertEqual(text.count("# Research kit pointers"), 1)
        # check_sync's comparison: a block naming another release than the released one is a problem
        import check_sync
        want = kitlib.pointer_block((self.kit / "tools" / "user-claude-md.md").read_text(encoding="utf-8"), "0.0.1")
        self.assertIsNotNone(check_sync.block_problem(want, text))

    def test_a_changed_red_lines_block_is_regenerated_and_the_rest_kept(self):
        self.assertEqual(self.install().returncode, 0)
        cm = self.home / ".claude" / "CLAUDE.md"
        text = cm.read_text(encoding="utf-8")
        cm.write_text("# Mine\n- my own line\n\n" + text.replace("1. No fabricated data.", "1. An older wording."),
                      encoding="utf-8", newline="\n")
        p = self.install()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        after = cm.read_text(encoding="utf-8")
        self.assertIn("1. No fabricated data.", after)
        self.assertNotIn("An older wording.", after)
        self.assertIn("# Mine\n- my own line\n", after)
        self.assertEqual(after.count("# Red lines (every project)"), 1)
        self.assertTrue(cm.with_name("CLAUDE.md.bak-kit-install").exists())

    def test_user_level_skills_are_exported_from_the_commit_and_compared(self):
        other = self.home / ".claude" / "skills" / "synced"
        other.mkdir(parents=True)
        (other / "x.md").write_text("another tool's\n", encoding="utf-8")
        p = self.install()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        cd = self.home / ".claude"
        demo = cd / "skills" / "demo"
        self.assertEqual((demo / "SKILL.md").read_text(encoding="utf-8"), "# demo\n")
        self.assertTrue((demo / "scripts" / "run.py").is_file())
        self.assertTrue((other / "x.md").is_file())          # a folder the kit does not own is left alone
        self.assertEqual(kitlib.user_skills_diff(self.kit, cd), [])
        # an uncommitted edit of the source does not reach the export; a hand edit of the export is seen
        (self.kit / kitlib.USER_SKILLS / "demo" / "SKILL.md").write_text("# edited\n", encoding="utf-8")
        kitlib.export_user_skills(self.kit, cd)
        self.assertEqual((demo / "SKILL.md").read_text(encoding="utf-8"), "# demo\n")
        (demo / "SKILL.md").write_text("# hand edit\n", encoding="utf-8")
        (demo / "stray.md").write_text("x\n", encoding="utf-8")
        self.assertEqual(kitlib.user_skills_diff(self.kit, cd), ["demo/SKILL.md", "demo/stray.md (not in the commit)"])
        out = self.run_tool("check_sync.py", "--kit", str(self.kit), "--home", str(self.home), "--skip-installed").stdout
        self.assertTrue(any(ln.startswith("FAIL") and "user-level skills" in ln for ln in out.splitlines()), out)
        kitlib.export_user_skills(self.kit, cd)
        self.assertEqual(kitlib.user_skills_diff(self.kit, cd), [])
        self.assertFalse((demo / "stray.md").exists())

    def test_dry_run_writes_nothing(self):
        p = self.install("--dry-run")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertFalse(self.home.exists())
        self.assertFalse(self.rh.exists())

    def test_check_sync_sees_an_edited_release_folder_and_a_missing_home(self):
        self.assertEqual(self.install().returncode, 0)
        rel = self.home / ".claude" / kitlib.RELEASE_DIR
        (rel / kitlib.PLUGIN / "rules" / "red-lines.md").write_text("edited\n", encoding="utf-8")
        p = self.run_tool("check_sync.py", "--home", str(self.home), "--skip-installed")
        self.assertEqual(p.returncode, 1)
        self.assertIn("FAIL the release folder", p.stdout)
        kitlib.export_release(self.kit, rel)
        shutil.rmtree(self.rh / "venues")
        p = self.run_tool("check_sync.py", "--home", str(self.home), "--skip-installed")
        self.assertIn("missing: venues/", p.stdout)

    def test_release_delivers_the_commit_to_the_release_folder(self):
        self.assertEqual(self.install().returncode, 0)
        rules = self.kit / kitlib.PLUGIN / "rules" / "red-lines.md"
        rules.write_text(RULES + "\nA new rule.\n", encoding="utf-8", newline="\n")
        rel = self.home / ".claude" / kitlib.RELEASE_DIR / kitlib.PLUGIN
        self.assertNotIn("A new rule.", (rel / "rules" / "red-lines.md").read_text(encoding="utf-8"))
        git(self.kit, "commit", "-qam", "a rule")
        kitlib.export_release(self.kit, rel.parent)
        self.assertIn("A new rule.", (rel / "rules" / "red-lines.md").read_text(encoding="utf-8"))


class Hooks(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.cd = Path(d.name) / ".claude"
        self.kit = Path(d.name) / "kit"

    def test_registers_missing_hooks_once_and_keeps_other_settings(self):
        self.cd.mkdir()
        sf = self.cd / "settings.json"
        sf.write_text(json.dumps({"model": "x", "hooks": {"PreToolUse": []}}), encoding="utf-8")
        self.assertTrue(install.ensure_hooks(self.cd, self.kit, False).startswith("hooks   registered"))
        data = json.loads(sf.read_text(encoding="utf-8"))
        self.assertEqual(data["model"], "x")
        self.assertEqual(kitlib.hook_problems(data, self.kit), [])
        self.assertEqual(len(list(self.cd.glob("settings.json.pre-kit-*"))), 1)
        self.assertTrue(install.ensure_hooks(self.cd, self.kit, False).startswith("hooks   present"))
        self.assertEqual(len(json.loads(sf.read_text(encoding="utf-8"))["hooks"]["PreToolUse"]), len(kitlib.HOOKS))

    def test_dry_run_and_unreadable_settings_change_nothing(self):
        self.assertTrue(install.ensure_hooks(self.cd, self.kit, True).startswith("hooks   would register"))
        self.assertFalse((self.cd / "settings.json").exists())
        self.cd.mkdir()
        (self.cd / "settings.json").write_text("{not json", encoding="utf-8")
        self.assertTrue(install.ensure_hooks(self.cd, self.kit, False).startswith("CONFLICT"))
        self.assertEqual((self.cd / "settings.json").read_text(encoding="utf-8"), "{not json")

    def test_wildcard_matcher_counts_as_present_and_another_tool_does_not(self):
        hooks = [{"type": "command", "command": kitlib.hook_command(self.kit, "heredoc_guard.py")}]

        def heredoc(settings):  # the heredoc guard's problems alone (the agent guard is another file)
            return [p for p in kitlib.hook_problems(settings, self.kit) if p.startswith("heredoc_guard.py")]
        self.assertEqual(heredoc({"hooks": {"PreToolUse": [{"matcher": "*", "hooks": hooks}]}}), [])
        self.assertEqual(heredoc({"hooks": {"PreToolUse": [{"matcher": "Edit|Bash|PowerShell", "hooks": hooks}]}}), [])
        # the guard is registered for both shells: a Bash-only group leaves PowerShell unguarded
        self.assertEqual(heredoc({"hooks": {"PreToolUse": [{"matcher": "Edit|Bash", "hooks": hooks}]}}),
                         ["heredoc_guard.py (matcher PowerShell)"])
        self.assertEqual(len(heredoc({"hooks": {"PreToolUse": [{"matcher": "Edit", "hooks": hooks}]}})), 2)

    def test_settings_with_a_bom_reads(self):
        self.cd.mkdir()
        sf = self.cd / "settings.json"
        sf.write_bytes(b"\xef\xbb\xbf" + json.dumps({"hooks": {}}).encode("utf-8"))
        self.assertEqual(json.loads(kitlib.read_text(sf, "utf-8-sig")), {"hooks": {}})
        self.assertTrue(install.ensure_hooks(self.cd, self.kit, False).startswith("hooks   registered"))

    def test_hook_problems_needs_this_kits_file_and_matcher(self):
        other = {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
            {"type": "command", "command": 'python "D:/elsewhere/tools/hooks/heredoc_guard.py"'}]}]}}
        self.assertEqual(len(kitlib.hook_problems(other, self.kit)), len(kitlib.HOOKS))
        ok = {"hooks": {"PreToolUse": [{"matcher": s["matcher"], "hooks": [
            {"type": "command", "command": kitlib.hook_command(self.kit, s["file"]).replace("/", "\\")}]}
            for s in kitlib.HOOKS]}}
        self.assertEqual(kitlib.hook_problems(ok, self.kit), [])


class KitlibInputs(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.home = Path(d.name)
        (self.home / ".claude" / "plugins").mkdir(parents=True)

    def test_pointer_files_with_bom_empty_and_absent(self):
        kr = self.home / ".claude" / kitlib.KIT_POINTER
        kr.write_bytes("\ufeffE:/kit\n".encode("utf-8"))
        self.assertEqual(kitlib.kit_root(self.home), Path("E:/kit"))
        kr.write_text("\n", encoding="utf-8")
        with self.assertRaises(SystemExit):
            kitlib.kit_root(self.home)
        self.assertIsNone(kitlib.research_home(self.home))  # absent: tools degrade, they do not stop
        (self.home / ".claude" / kitlib.HOME_POINTER).write_text("D:/data\n", encoding="utf-8")
        self.assertEqual(kitlib.research_home(self.home), Path("D:/data"))

    def test_corrupt_plugin_record_is_a_message(self):
        f = self.home / ".claude" / "plugins" / "installed_plugins.json"
        f.write_text("{broken", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unreadable"):
            kitlib.installed_record(self.home)

    def test_read_text_names_a_non_utf8_file(self):
        f = self.home / "latin1.md"
        f.write_bytes("caf\xe9\n".encode("latin-1"))
        with self.assertRaisesRegex(SystemExit, "latin1.md: not UTF-8"):
            kitlib.read_text(f)

    def test_tree_diff_eol_insensitive(self):
        a, b = self.home / "a", self.home / "b"
        a.mkdir()
        b.mkdir()
        (a / "x.md").write_bytes(b"one\r\ntwo\r\n")
        (b / "x.md").write_bytes(b"one\ntwo\n")
        self.assertEqual(kitlib.tree_diff(a, b), ["x.md"])
        self.assertEqual(kitlib.tree_diff(a, b, eol_insensitive=True), [])
        (b / "x.md").write_bytes(b"one\nthree\n")
        self.assertEqual(kitlib.tree_diff(a, b, eol_insensitive=True), ["x.md"])


class UpdateInstalled(unittest.TestCase):
    """release.update_installed: the CLI step proves itself by reading the installed record back."""

    def setUp(self):
        self.calls = []

    def runner(self, code=0):
        def run(cmd, cwd=None):
            self.calls.append((list(cmd), Path(cwd)))
            return subprocess.CompletedProcess(cmd, code)
        return run

    def test_runs_outside_the_kit_at_user_scope_and_reads_the_record_back(self):
        ok = release.update_installed("claude", "1.2.3", False, runner=self.runner(), record=lambda: {"version": "1.2.3"})
        self.assertTrue(ok)
        self.assertEqual(len(self.calls), 2)
        for cmd, cwd in self.calls:
            self.assertNotEqual(cwd.resolve(), release.KIT.resolve())
            self.assertNotIn(release.KIT.resolve(), cwd.resolve().parents)
        self.assertEqual(self.calls[1][0][-2:], ["--scope", "user"])

    def test_exit_zero_with_an_unchanged_record_is_a_failure(self):
        # the defect of 2026-11-22: the CLI said "already at the latest version", exit 0, record unchanged
        ok = release.update_installed("claude", "1.2.3", False, runner=self.runner(0), record=lambda: {"version": "1.2.2"})
        self.assertFalse(ok)

    def test_a_failing_cli_or_a_missing_record_is_a_failure(self):
        self.assertFalse(release.update_installed("claude", "1.2.3", False, runner=self.runner(1), record=lambda: {"version": "1.2.3"}))
        self.assertFalse(release.update_installed("claude", "1.2.3", False, runner=self.runner(0), record=lambda: None))

    def test_dry_run_calls_nothing(self):
        self.assertTrue(release.update_installed("claude", "1.2.3", True, runner=self.runner(), record=lambda: None))
        self.assertEqual(self.calls, [])


class Discovery(unittest.TestCase):
    def test_every_test_is_a_unittest_method(self):
        """`python -m unittest discover -s tools/tests` (CONTRACT §4) runs TestCase methods only;
        a module-level test function would be skipped without a word."""
        bare = [f"{p.name}: {m}" for p in sorted(Path(__file__).parent.glob("test_*.py"))
                for m in re.findall(r"^def (test_\w+)", p.read_text(encoding="utf-8"), re.M)]
        self.assertEqual(bare, [])


if __name__ == "__main__":
    unittest.main()
