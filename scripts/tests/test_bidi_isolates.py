import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


LINTER = Path(__file__).resolve().parents[1] / "rtl_ltr_linter.py"


class BidiIsolateTests(unittest.TestCase):
    def test_lints_isolated_titles_and_continues_with_the_next_entry(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "books-he.md"
            log = root / "report.log"
            # The escapes make the otherwise invisible isolate boundaries explicit.
            source.write_text(
                "* [ספר על \u2066Python\u2069](https://example.org/1)\n"
                "* [Learn \u2067עברית\u2069](https://example.org/2)\n"
                "* [ספר על \u2068CSS\u2069](https://example.org/3)\n"
                "* [מבוא ל-Java](https://example.org/4)\n"
                "* [Plain English](https://example.org/5)\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [sys.executable, str(LINTER), str(source), "--log-file", str(log)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            findings = log.read_text(encoding="utf-8")
            self.assertIn("line=4::BIDI mismatch in title:", findings)
            self.assertNotIn("line=5::", findings)
