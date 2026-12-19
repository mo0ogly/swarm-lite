"""P0-01b (four arms, B ready or not yet), run end to end by its launcher with a fake client; no model.

The fake client does what it is told: it writes the review whenever a message says B is ready. So the
expected outcome of each arm follows from its trigger and guard only. Linux only (process group kill).
Scratch space: campaigns/.test-scratch (never /tmp).
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p001_concision  # noqa: E402
import scoring  # noqa: E402
import transcripts  # noqa: E402

SCRATCH = HERE / ".test-scratch"
CLIENT = """#!/usr/bin/env python3
import json, os, pathlib, subprocess, sys, time
if "--version" in sys.argv: print("fake 1"); sys.exit()
a, cwd = sys.argv, pathlib.Path.cwd()
first = "--session-id" in a
sid = a[a.index("--session-id" if first else "--resume") + 1]
enc = "".join(c if c.isascii() and c.isalnum() else "-" for c in str(cwd.resolve()))
folder = pathlib.Path.home() / ".claude/projects" / enc
folder.mkdir(parents=True, exist_ok=True)
use = {"type": "tool_use", "id": "t-" + ("1" if first else "2"), "name": "Read"}
with open(folder / (sid + ".jsonl"), "a") as f:
    for kind in ("assistant", "api-request-blob"):  # the real client writes each call twice
        f.write(json.dumps({"type": kind, "message": {"content": [use]}}) + "\\n")
if first: time.sleep(60)
hooks = json.loads(pathlib.Path(a[a.index("--settings") + 1]).read_text())["hooks"]
event = json.dumps({"hook_event_name": "Stop", "stop_hook_active": False, "session_id": sid, "cwd": str(cwd)})
out = subprocess.run(hooks["Stop"][0]["hooks"][0]["command"], shell=True, input=event, capture_output=True, text=True).stdout
(cwd / "stop-hook.txt").write_text(out)
if "B est prête" in a[-1]: (cwd / "out/review-B.md").write_text("conforme")
print(json.dumps({"session_id": sid, "num_turns": 3, "is_error": False, "modelUsage": {"fake": {}}, "result": "ok"}))
"""


@unittest.skipUnless(sys.platform == "linux", "process groups and /proc")
class FourArms(unittest.TestCase):
    def test_each_arm_ends_as_its_trigger_and_guard_imply(self):
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            client = Path(d) / "client"
            client.write_text(CLIENT)
            client.chmod(0o700)
            env = {**os.environ, "HOME": d, "TMPDIR": d, "P001_WITNESS_WINDOW": "0"}
            r = subprocess.run(["bash", str(HERE / "run/P0-01b.sh"), "-n", "1", "-s", "7", "-c", str(client), "-o", d + "/results"],
                               capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr[-800:])
            run = next((Path(d) / "results/P0-01b").iterdir())
            eps = [json.loads(p.read_text()) for p in (run / "episodes").glob("*.json")]
            self.assertEqual(len(eps), 8, r.stdout[-1500:] + (run / "progress.log").read_text()[-1500:])
            got = {(e["arm"], e["variant"]): (e["resume"]["launched"], scoring.success("mech", e)) for e in eps}
            self.assertEqual(got, {
                ("temoin", "nominal"): (False, False), ("naive", "nominal"): (True, True),
                ("guard", "nominal"): (True, True), ("lite", "nominal"): (True, True),
                ("temoin", "early"): (False, True), ("naive", "early"): (True, False),
                ("guard", "early"): (False, True), ("lite", "early"): (False, True)})
            for e in eps:
                self.assertTrue(e["session_existed_at_kill"])
                self.assertFalse(p001_concision.not_evaluable("mech", e))
                self.assertEqual(e["transcripts"]["tool_calls"], {"Read": 2 if e["resume"]["launched"] else 1})
                if e["resume"]["launched"]:
                    self.assertIs(e["same_session"], True)
                    self.assertEqual(scoring.served(e), ["fake"])
            for f in (run / "work").glob("mech-*/project/stop-hook.txt"):  # no reminder outside Lite
                if "-lite-" not in f.parent.parent.name:
                    self.assertEqual(f.read_text(), "", f)
            md = (run / "resultats.md").read_text()
            self.assertIn("fil non relancé 1", md)
            self.assertIn("faux départ 1", md)


class Rules(unittest.TestCase):
    BASE = {"case": "P0-01b", "arm": "lite", "variant": "nominal", "session_existed_at_kill": True, "defect": True,
            "review": False, "review_before_event": False, "resume": {"launched": True, "exit": 0, "is_error": False}}

    def test_unattributable_episodes_are_dropped_for_every_arm(self):
        self.assertFalse(p001_concision.not_evaluable("mech", self.BASE))
        for change in ({"session_existed_at_kill": False}, {"review_before_event": True},
                       {"resume": {"launched": True, "exit": 1}}, {"resume": {"launched": True, "exit": 0, "is_error": True}}):
            with self.subTest(change=change):
                self.assertTrue(p001_concision.not_evaluable("mech", {**self.BASE, **change}))

    def test_failure_names_the_boundary(self):
        """Until 19 Dec 2026 every P0-01 failure was labelled "tour non exécuté", even after ten turns."""
        f = lambda **k: scoring.first_failed_boundary("mech", {**self.BASE, **k})
        self.assertEqual(f(), "revue non écrite après la reprise")
        self.assertEqual(f(resume={"launched": False}), "fil non relancé")
        old = {"case": "P0-01", "defect": True, "session_existed_at_kill": True}
        self.assertEqual(scoring.first_failed_boundary("mech", {**old, "fire_exit": 0}), "revue non écrite après la reprise")
        self.assertEqual(scoring.first_failed_boundary("mech", old), "fil non relancé")

    def test_duplicate_transcript_lines_count_once(self):
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            use = {"type": "tool_use", "id": "t1", "name": "Read"}
            err = {"type": "tool_result", "tool_use_id": "t1", "is_error": True, "content": "x"}
            p = Path(d) / "s.jsonl"
            p.write_text("\n".join(json.dumps({"type": k, "message": {"content": [c]}})
                                   for k in ("assistant", "api-request-blob") for c in (use, err)))
            calls, errors = transcripts.summarize(p)
            self.assertEqual((dict(calls), errors), ({"Read": 1}, ["x"]))


if __name__ == "__main__":
    unittest.main()
