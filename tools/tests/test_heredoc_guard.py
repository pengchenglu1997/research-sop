"""tools/hooks/heredoc_guard.py: which Bash commands it refuses."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "hooks" / "heredoc_guard.py"
BS = "\\"


def decide(cmd, tool="Bash"):
    p = subprocess.run([sys.executable, str(HOOK)], input=json.dumps({"tool_name": tool, "tool_input": {"command": cmd}}),
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"] if p.stdout.strip() else "pass"


class HeredocGuard(unittest.TestCase):
    def test_denies_backslash_heredoc_to_python(self):
        self.assertEqual(decide("python - <<'EOF'\nprint('a" + BS + "nb')\nEOF"), "deny")

    def test_denies_piped_heredoc(self):
        self.assertEqual(decide("cat <<EOF | python -\nx = r'" + BS + "d'\nEOF"), "deny")

    def test_denies_python_c_and_sed(self):
        self.assertEqual(decide('python -c "print(\'' + BS + 'n\')"'), "deny")
        self.assertEqual(decide("sed -i 's#" + BS + "[x#y#' f.txt"), "deny")

    def test_passes_plain_and_unrelated(self):
        self.assertEqual(decide("python - <<'EOF'\nprint('plain')\nEOF"), "pass")
        self.assertEqual(decide("git commit -q -F - <<'EOF'\nmsg with a " + BS + " in it\nEOF"), "pass")
        self.assertEqual(decide("grep -n '" + BS + "d' file"), "pass")
        self.assertEqual(decide("ls -la"), "pass")

    def test_powershell_here_strings_fed_to_an_interpreter_are_denied(self):
        ps = "PowerShell"
        self.assertEqual(decide("@'\nimport re\nprint(re.sub(r'" + BS + "s+', ' ', 'a  b'))\n'@ | python -", ps), "deny")
        self.assertEqual(decide('@"\nx = "C:' + BS + 'temp"\n"@ | py -3 -', ps), "deny")
        self.assertEqual(decide("$s = @'\nprint('" + BS + "n')\n'@\npython -c $s", ps), "deny")

    def test_powershell_command_strings_and_inline_scripts_are_denied(self):
        for tool in ("PowerShell", "Bash"):
            self.assertEqual(decide('powershell -NoProfile -Command "Get-Content a | % { $_ -replace \'' + BS + 'd\', \'\' }"', tool), "deny", tool)
            self.assertEqual(decide("pwsh -c 'python -c \"print(1" + BS + "n)\"'", tool), "deny", tool)
        self.assertEqual(decide('python -c "print(\'' + BS + 'n\')"', "PowerShell"), "deny")

    def test_powershell_forms_that_pass(self):
        ps = "PowerShell"
        self.assertEqual(decide("@'\nprint('plain')\n'@ | python -", ps), "pass")
        self.assertEqual(decide("git commit -m @'\nmsg with C:" + BS + "path\n'@", ps), "pass")  # no interpreter reads it
        self.assertEqual(decide("Get-ChildItem C:" + BS + "Users | Select-Object Name", ps), "pass")
        self.assertEqual(decide("powershell -Command \"Get-Date\"", ps), "pass")
        self.assertEqual(decide("python C:" + BS + "scripts" + BS + "fix.py --in a.tex", ps), "pass")
        self.assertEqual(decide("@'\nprint('" + BS + "n')\n'@ | python -  # heredoc-guard: ok", ps), "pass")
        # the guard's own advice: write the script to a file, then run the file
        self.assertEqual(decide("Set-Content fix.py @'\nimport re; re.sub(r'" + BS + "d', '', s)\n'@; python fix.py", ps), "pass")

    def test_other_tools_are_not_read(self):
        self.assertEqual(decide("python -c \"print('" + BS + "n')\"", "Read"), "pass")

    def test_marker_and_bad_payload(self):
        self.assertEqual(decide("python -c \"print('" + BS + "n')\"  # heredoc-guard: ok"), "pass")
        p = subprocess.run([sys.executable, str(HOOK)], input="not json", capture_output=True, text=True)
        self.assertEqual((p.returncode, p.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
