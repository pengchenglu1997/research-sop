"""Every script's --help prints on a legacy console code page (GBK, as on Chinese Windows)."""
import os
import pathlib
import subprocess
import sys
import unittest

SCRIPTS = pathlib.Path(__file__).resolve().parents[2] / "research-sop" / "scripts"


class HelpOnLegacyCodePage(unittest.TestCase):
    def test_help(self):
        env = dict(os.environ, PYTHONIOENCODING="gbk")
        env.pop("PYTHONUTF8", None)
        for f in sorted(SCRIPTS.glob("*.py")):
            with self.subTest(script=f.name):
                r = subprocess.run([sys.executable, str(f), "--help"], env=env, capture_output=True,
                                   stdin=subprocess.DEVNULL, timeout=120)
                self.assertNotIn(b"UnicodeEncodeError", r.stderr)


if __name__ == "__main__":
    unittest.main()
