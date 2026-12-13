"""Keep the executable README example and its expected report in sync."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from contract_diff import compare
from snapshot_pages import assemble_pages


ROOT = Path(__file__).resolve().parent
BEFORE = "examples/before.json"
AFTER = "examples/after.json"


class QuickStartTests(unittest.TestCase):
    def test_documented_commands_and_exit_codes(self):
        guide = (ROOT / "README.md").read_text(encoding="utf-8")
        expected = [{"tool": "lookup", "change": "field_changed", "field": "inputSchema"}]
        self.assertIn(json.dumps(expected, indent=2), guide)
        for second, flags, code, report in (
            (AFTER, [], 0, expected),
            (AFTER, ["--fail-on-change"], 1, expected),
            (BEFORE, ["--fail-on-change"], 0, []),
        ):
            with self.subTest(second=second, flags=flags):
                args = ["compare_captures.py", BEFORE, second, *flags]
                result = subprocess.run(
                    [sys.executable, *args], cwd=ROOT, text=True,
                    capture_output=True, timeout=10,
                )
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertEqual(json.loads(result.stdout), report)

    def test_only_the_new_required_input_changes_the_result(self):
        def capture(path):
            return assemble_pages(json.loads((ROOT / path).read_text(encoding="utf-8")))

        old, new = capture(BEFORE), capture(AFTER)
        lookup = next(t for t in new["tools"] if t["name"] == "lookup")
        lookup["inputSchema"]["required"].remove("collection")
        self.assertEqual(compare(old, new), [])
