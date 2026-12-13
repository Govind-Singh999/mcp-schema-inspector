import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from compare_captures import MAX_BYTES


SCRIPT = Path(__file__).with_name("compare_captures.py")


def capture(name="lookup", **fields):
    tool = {"name": name, "inputSchema": {"type": "object"}, **fields}
    return json.dumps([{"requestCursor": None, "response": {"tools": [tool]}}])


class CaptureCliTests(unittest.TestCase):
    def invoke(self, before, after, *flags):
        with tempfile.TemporaryDirectory() as directory:
            a, b = Path(directory) / "a.json", Path(directory) / "b.json"
            a.write_bytes(before.encode("utf-8") if isinstance(before, str) else before)
            b.write_bytes(after.encode("utf-8") if isinstance(after, str) else after)
            return subprocess.run([sys.executable, str(SCRIPT), str(a), str(b), *flags],
                                  capture_output=True, text=True, timeout=10)

    def test_unchanged(self):
        r = self.invoke(capture(), capture(), "--fail-on-change")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout), [])

    def test_changed_gate_and_default(self):
        for flags, code in ((("--fail-on-change",), 1), ((), 0)):
            with self.subTest(flags=flags):
                r = self.invoke(capture(), capture("status"), *flags)
                self.assertEqual(r.returncode, code)
                self.assertEqual(len(json.loads(r.stdout)), 2)

    def test_multi_page(self):
        a = json.loads(capture())
        a[0]["response"]["nextCursor"] = "next"
        a.append({"requestCursor": "next", "response": {"tools": []}})
        r = self.invoke(json.dumps(a), capture(), "--fail-on-change")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout), [])

    def test_incomplete_and_malformed(self):
        for bad in ('[{"requestCursor":null,"response":{"tools":[],"nextCursor":"next"}}]',
                    '{"private-marker":', b"\xff", "null"):
            with self.subTest(bad=bad):
                r = self.invoke(capture(), bad)
                self.assertEqual(r.returncode, 2)
                self.assertEqual(r.stdout, "")
                self.assertNotIn("private-marker", r.stderr)

    def test_ambiguous_and_nonfinite_json(self):
        for bad in ('[{"requestCursor":null,"response":{"tools":[],"tools":[]}}]',
                    capture().replace('"lookup"', 'NaN'),
                    capture().replace('"lookup"', '1e999')):
            with self.subTest(bad=bad):
                self.assertEqual(self.invoke(capture(), bad).returncode, 2)

    def test_byte_limit(self):
        self.assertEqual(self.invoke(capture(), b" " * (MAX_BYTES + 1)).returncode, 2)

    def test_sensitive_values_not_reported(self):
        r = self.invoke(capture(description="old-private-marker"),
                        capture(description="new-private-marker"), "--fail-on-change")
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("private-marker", r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout),
                         [{"tool": "lookup", "change": "field_changed", "field": "description"}])


if __name__ == "__main__":
    unittest.main()
