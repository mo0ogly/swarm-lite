"""End-to-end check of the campaign launcher's bookkeeping (no model, no client).

A fake campaign whose episodes crash must leave "crashed" stubs counted in n, and the run summary must
say whether every planned episode was recorded. Scratch space: campaigns/.test-scratch (never /tmp).
"""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"

FAKE = """#!/usr/bin/env bash
CAMPAIGN="FAKE"; KIND="cases"; DEFAULT_ARMS="temoin lite"
BENCH_FILES=()
source "{lib}"
run_episode() {{
  if [[ "$1" == "lite" ]]; then exit_code=1; return 1; fi   # the Lite arm crashes before writing a record
  python3 -c 'import json,sys; json.dump({{"case":"FAKE","arm":sys.argv[1],"episode":sys.argv[2],"exit":0,"defect":False}}, open(sys.argv[3]+"/FAKE-"+sys.argv[1]+"-"+sys.argv[2]+".json","w"))' "$1" "$3" "$EPISODES"
}}
run_plan -
finish
"""


class Relaunch(unittest.TestCase):
    def test_crash_stub_counted_and_run_marked(self):
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            script = Path(d) / "FAKE.sh"
            script.write_text(FAKE.format(lib=HERE / "run" / "lib.sh"))
            out = Path(d) / "results"
            env = {**os.environ, "TMPDIR": d}
            r = subprocess.run(["bash", str(script), "-n", "2", "-s", "7", "-o", str(out)], capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr[-800:])
            run = next((out / "FAKE").iterdir())
            stubs = sorted(p.name for p in (run / "episodes").glob("CRASHED-*.json"))
            self.assertEqual(stubs, ["CRASHED-lite---1.json", "CRASHED-lite---2.json"])
            rec = json.loads((run / "episodes" / stubs[0]).read_text())
            self.assertTrue(rec["crashed"] and rec["defect"])
            md = (run / "resultats.md").read_text()
            self.assertIn("Épisodes prévus (order.txt) : 4 ; enregistrés : 4", md)
            self.assertIn("| lite | - | 2 | 2 | 2 |", md)  # n=2, interruptions=2, plantés=2
            man = json.loads((run / "manifest.json").read_text())
            self.assertIn("finished_utc", man)
            self.assertFalse(man["code_drift"])


if __name__ == "__main__":
    unittest.main()
