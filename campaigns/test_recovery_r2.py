"""Offline regression for the serial recovery bench."""
import json
from pathlib import Path
import tempfile
import unittest

import recovery_r2


class RecoveryBench(unittest.TestCase):
    def test_serial(self):
        """Check evidence, duplicate detection and refusal to reuse a run."""
        with tempfile.TemporaryDirectory() as root:
            out = Path(root) / "batch"
            recovery_r2.run(out)
            rows = [json.loads(line) for line in (out / "phases.jsonl").read_text().splitlines()]
            self.assertEqual(len(rows), 60)
            self.assertEqual(json.loads((out / "complete.json").read_text())["controls"], 6)
            self.assertEqual(sum(r["status"] == 73 for r in rows), 6)
            self.assertEqual(sum(r["status"] == 74 for r in rows), 4)
            self.assertEqual({r["case"] for r in rows if r["phase"] == "fresh" and
                              len(r["effects"]) == 2}, {"ambiguous", "blind"})
            with self.assertRaises(FileExistsError):
                recovery_r2.run(out)
