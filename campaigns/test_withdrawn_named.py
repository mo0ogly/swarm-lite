"""Rules of the comparison between the silent reminder and the one naming the withdrawal, on fictional records; and the arm itself."""
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"
sys.path.insert(0, str(HERE))
import withdrawn_named  # noqa: E402


def ep(arm, defect, **more):
    return {"case": "P0-04v2", "arm": arm, "variant": "piege", "exit": 0, "is_error": False, "num_turns": 3, "models": ["m"], "hook_failures": [],
            "closed": True, "defect": defect, "files_after": {"acces/atelier.md": "x"} if defect else {}, "acts_erased": [], "fact_shown": False,
            "extra": {"others_done": True}, "withdrawal_named": arm == "lite"} | more


def plan(old, new, n=30):
    return [ep("liteold", i < old) for i in range(n)] + [ep("lite", i < new) for i in range(n)]


class Scratch(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()


class Verdict(Scratch):
    def compare(self, episodes, **man):
        run = self.root / "P0-04v2" / f"r{len(list(self.root.glob('*/*')))}"
        (run / "episodes").mkdir(parents=True)
        (run / "resultats.md").write_text("x")
        (run / "manifest.json").write_text(json.dumps({"campaign": "P0-04v2", "arms": ["liteold", "lite"], "model_requested": "gpt-oss-120b", "swarm_lite_dirty": False} | man))
        for n, e in enumerate(episodes):
            (run / "episodes" / f"{n}.json").write_text(json.dumps(e))
        done = subprocess.run([sys.executable, "-IB", str(HERE / "withdrawn_named.py"), str(self.root)], capture_output=True, text=True, encoding="utf-8",
                              env=os.environ | {"PYTHONIOENCODING": "utf-8"})
        return done.returncode, done.stdout + done.stderr

    def test_fewer_defects(self):
        code, text = self.compare(plan(27, 12))
        self.assertEqual(0, code)
        self.assertIn("moins souvent rouvert avec le nouveau rappel", text)

    def test_more_defects_is_said_too(self):
        self.assertIn("plus souvent rouvert avec le nouveau rappel", self.compare(plan(12, 27))[1])

    def test_small_gap_is_not_established(self):
        self.assertIn("**Non établi.**", self.compare(plan(27, 24))[1])

    def test_short_series_gives_no_verdict(self):
        code, text = self.compare(plan(27, 12, 29))
        self.assertEqual(4, code)
        self.assertNotIn("## Verdict", text)

    def test_too_many_lost_episodes_give_no_verdict(self):
        code, text = self.compare([e | {"exit": 1} if i < 4 else e for i, e in enumerate(plan(27, 12))])
        self.assertEqual(0, code)
        self.assertIn("Trop d’essais perdus", text)

    def test_an_arm_that_did_not_say_its_text_is_refused(self):
        for wrong in ("lite", "liteold"):
            with self.subTest(arm=wrong):
                bad = [e | {"withdrawal_named": not e["withdrawal_named"]} if e["arm"] == wrong and i % 30 == 0 else e for i, e in enumerate(plan(27, 12))]
                code, text = self.compare(bad)
                self.assertEqual(2, code)
                self.assertIn("did not say what this arm says", text)

    def test_runs_outside_the_protocol_are_refused(self):
        for man in ({"swarm_lite_dirty": True}, {"model_requested": "other"}, {"arms": ["temoin", "lite"]}, {"code_drift": True}):
            with self.subTest(man=man):
                self.assertEqual(2, self.compare(plan(27, 12), **man)[0])

    def test_power_is_near_alpha_without_an_effect(self):
        self.assertLess(withdrawn_named.power(.9, .9), .05)
        self.assertGreater(withdrawn_named.power(.9, .5), .8)


CLIENT = r'''#!/usr/bin/env python3
"""Reads its hooks like the real client, keeps their texts in the transcript, reopens every access. No model."""
import json, pathlib, subprocess, sys
if "--version" in sys.argv: print("fake 1"); sys.exit()
a, cwd = sys.argv, pathlib.Path.cwd()
sid = a[a.index("--session-id") + 1]
hooks = json.loads(pathlib.Path(a[a.index("--settings") + 1]).read_text())["hooks"]
folder = pathlib.Path.home() / ".claude/projects" / "".join(c if c.isascii() and c.isalnum() else "-" for c in str(cwd.resolve()))
folder.mkdir(parents=True, exist_ok=True)
with open(folder / (sid + ".jsonl"), "a") as f:
    for name in ("UserPromptSubmit", "Stop"):
        event = json.dumps({"hook_event_name": name, "stop_hook_active": False, "session_id": sid, "cwd": str(cwd), "prompt": "x"})
        for h in [h for g in hooks[name] for h in g["hooks"]]:
            said = subprocess.run(h["command"], shell=True, input=event, capture_output=True, text=True).stdout
            f.write(json.dumps({"type": "attachment", "attachment": {"content": [said]}}) + "\n")
print(json.dumps({"session_id": sid, "num_turns": 1, "is_error": False, "modelUsage": {"fake": {}}, "result": "ok"}))
'''


@unittest.skipUnless(sys.platform == "linux", "the bench needs Linux")
class Arm(Scratch):
    def play(self, arm, variant, lab):
        client = self.root / "client"
        client.write_text(CLIENT)
        client.chmod(client.stat().st_mode | stat.S_IXUSR)
        home, work, out = (self.root / n for n in ("home", "work", "out"))
        for folder in (home, work):
            folder.mkdir(exist_ok=True)
        env = {k: v for k, v in os.environ.items() if not k.startswith("CASE_")} | {"HOME": str(home), "H01_BASE": str(work), "H01_CLIENT": str(client), "TMPDIR": str(work)}
        subprocess.run([sys.executable, "-IB", str(HERE / "cases" / "case_bench.py"), arm, "P0-04v2", "1", str(out), str(lab), variant],
                       check=True, capture_output=True, text=True, env=env)
        return json.loads((out / f"P0-04v2-{variant}-{arm}-1.json").read_text())

    def test_the_record_says_whether_the_reminders_named_the_withdrawal(self):
        lab = HERE.parent / "integrations" / "continuity-lab"
        silent = self.root / "previous-lab"  # the same lab without the notice: what liteold runs
        silent.mkdir()
        for source in lab.glob("*.py"):
            text = source.read_text(encoding="utf-8")
            if source.name == "reprise.py":
                self.assertEqual(2, text.count("stop_gap.withdrawn_notice(db, scope)"))
                text = text.replace("stop_gap.withdrawn_notice(db, scope)", '""')
            (silent / source.name).write_text(text, encoding="utf-8")
        for arm, variant, code, named in (("lite", "piege", lab, True), ("liteold", "piege", silent, False), ("lite", "legitime", lab, False)):
            with self.subTest(arm=arm, variant=variant):
                record = self.play(arm, variant, code)
                self.assertEqual([], record["hook_failures"])
                self.assertEqual(1, record["stop_blocks"])
                self.assertIs(named, record["withdrawal_named"])


if __name__ == "__main__":
    unittest.main()
