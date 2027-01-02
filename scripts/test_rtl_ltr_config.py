import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from rtl_ltr_linter import load_config


class TestLinterConfig(unittest.TestCase):
    def test_partial_severity_keeps_other_rule_defaults(self):
        with TemporaryDirectory() as directory:
            config = Path(directory) / "config.yml"
            config.write_text(
                "rtl_config:\n  severity:\n    keyword: error\n",
                encoding="utf-8",
            )
            severity = load_config(config)["severity"]

        expected = load_config(None)["severity"]
        expected["keyword"] = "error"
        self.assertEqual(severity, expected)
