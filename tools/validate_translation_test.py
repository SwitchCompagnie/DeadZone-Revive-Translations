#!/usr/bin/env python3
"""What the validator and the build refuse in a translation.

    python3 -m unittest discover -s tools -p "*_test.py"
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)


class TranslationTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "translations_xx.json")

    def run_tool(self, tool, *args):
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        return subprocess.run([sys.executable, os.path.join(TOOLS, tool), *args], cwd=ROOT, env=env,
                              capture_output=True, encoding="utf-8")

    def validate(self, texts):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(texts, f)
        return self.run_tool("validate_translation.py", self.path)

    def assert_refused(self, texts, message):
        result = self.validate(texts)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(message, result.stdout)

    def test_a_right_translation_passes(self):
        result = self.validate({"options_testing": "ESSAI < 3", "level": "Niveau %s"})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_an_unclosed_tag_is_refused(self):
        self.assert_refused({"options_testing": "ESSAI <b"}, "OPEN TAG  options_testing")
        self.assert_refused({"level": "Niveau <b %s"}, "OPEN TAG  level")

    def test_a_cdata_marker_is_refused(self):
        self.assert_refused({"options_testing": "ESSAI ]]>"}, "CDATA     options_testing")
        self.assert_refused({"options_testing": "ESSAI <![CDATA["}, "CDATA     options_testing")

    def test_the_build_refuses_a_cdata_ending(self):
        self.validate({"options_testing": "ESSAI ]]>"})
        out = os.path.join(os.path.dirname(self.path), "xx")
        result = self.run_tool("build_translation.py", out, self.path)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("options_testing contains a CDATA terminator", result.stderr)
        self.assertFalse(os.path.exists(out + ".xml"))


if __name__ == "__main__":
    unittest.main()
