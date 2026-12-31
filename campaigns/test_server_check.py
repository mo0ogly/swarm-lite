"""The launcher option -w: an outage must cost waiting, never episodes (no model, no real client).

Scratch space: campaigns/.test-scratch (never /tmp).
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"
sys.path.insert(0, str(HERE))
import server_check  # noqa: E402

# The n-th question gets the n-th word of plan.txt; after the last word, the last one is repeated.
CLIENT = """#!/usr/bin/env python3
import json, os, pathlib, sys, time
here = pathlib.Path(__file__).parent
if "--version" in sys.argv: print("fake 1"); sys.exit()
with open(here / "asked", "a") as f: f.write(os.getcwd() + "\\n")
plan = (here / "plan.txt").read_text().split()
step = plan[min(len((here / "asked").read_text().splitlines()), len(plan)) - 1]
if step == "hang": time.sleep(600)
if step == "crash": sys.exit("cannot reach secret-host.example")
if step == "text": print("API Error: 500 secret-host.example"); sys.exit(0)
print(json.dumps({"is_error": step == "error", "result": {"ok": "ok", "empty": " "}.get(step, "secret-host.example")}))
"""
LAUNCHER = """#!/usr/bin/env bash
CAMPAIGN="FAKE"; KIND="{kind}"; DEFAULT_ARMS="temoin lite"
BENCH_FILES=()
source "{lib}"
run_episode() {{
  echo "$*" >> "{log}"
  python3 -c 'import json,sys; json.dump({{"case":"FAKE","arm":sys.argv[1],"episode":sys.argv[2],"exit":0,"defect":False}}, open(sys.argv[3]+"/FAKE-"+sys.argv[1]+"-"+sys.argv[2]+".json","w"))' "$1" "$3" "$EPISODES"
}}
run_plan -
finish
"""


class ServerCheck(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.client = self.dir / "client"
        self.client.write_text(CLIENT)
        self.client.chmod(0o700)
        self.env = {**os.environ, "TMPDIR": str(self.dir), "CAMPAIGN_PROBE_PAUSE": "0", "CAMPAIGN_PROBE_TIMEOUT": "20"}

    def launch(self, plan, *options, kind="cases", code=0, **env):
        """Play the plan; (result, run folder or None). Another exit code than ``code`` fails here, with both streams, before any file is read."""
        (self.dir / "plan.txt").write_text(plan)
        script = self.dir / "FAKE.sh"
        script.write_text(LAUNCHER.format(lib=HERE / "run" / "lib.sh", log=self.dir / "ran", kind=kind))
        r = subprocess.run(["bash", str(script), "-n", "2", "-s", "7", "-c", str(self.client), "-o", str(self.dir / "results"), *options],
                           capture_output=True, text=True, env=self.env | env)
        self.assertEqual(code, r.returncode, f"stdout: {r.stdout[-800:]}\nstderr: {r.stderr[-800:]}")
        runs = list((self.dir / "results" / "FAKE").glob("*")) if (self.dir / "results" / "FAKE").exists() else []
        return r, runs[0] if runs else None

    def asked(self):
        p = self.dir / "asked"
        return len(p.read_text().splitlines()) if p.exists() else 0

    def test_without_the_option_nothing_is_asked(self):
        r, run = self.launch("crash")
        self.assertEqual((r.returncode, self.asked(), len(list((run / "episodes").iterdir()))), (0, 0, 4), r.stderr[-600:])
        self.assertFalse((run / "server.jsonl").exists() or (run / "not-run.txt").exists())
        self.assertIsNone(json.loads((run / "manifest.json").read_text())["server_wait_seconds"])

    def test_outage_between_two_episodes_is_waited_out(self):
        """The first episode runs, three questions fail, then the model is back: four episodes, none lost."""
        r, run = self.launch("ok crash error text ok", "-w", "60")
        self.assertEqual(r.returncode, 0, r.stderr[-600:])
        self.assertEqual(sorted(p.name[:4] for p in (run / "episodes").iterdir()), ["FAKE"] * 4)
        log = [json.loads(line) for line in (run / "server.jsonl").read_text().splitlines()]
        self.assertEqual([x["answered"] for x in log], [True, False, False, False, True, True, True])
        self.assertFalse((run / "not-run.txt").exists())
        self.assertEqual(json.loads((run / "manifest.json").read_text())["server_wait_seconds"], 60)

    def test_outage_too_long_stops_and_lists_what_did_not_run(self):
        r, run = self.launch("ok error", "-w", "1", code=5, CAMPAIGN_PROBE_PAUSE="2")
        self.assertEqual(r.returncode, 5, r.stdout[-600:])
        order = (run / "order.txt").read_text().splitlines()
        self.assertEqual((run / "not-run.txt").read_text().splitlines(), order[1:])
        self.assertEqual((self.dir / "ran").read_text().splitlines(), order[:1])
        self.assertEqual(self.asked(), 2)  # once the wait is over, the later episodes do not wait again
        self.assertEqual(len(list((run / "episodes").iterdir())), 1)  # no crash stub: they never started
        self.assertIn("**incomplète**", (run / "resultats.md").read_text())

    def test_the_text_of_an_error_is_never_kept(self):
        _, run = self.launch("crash error text empty ok", "-w", "60")
        log = (run / "server.jsonl").read_text()
        self.assertNotIn("secret", log)
        self.assertEqual([json.loads(x)["cause"] for x in log.splitlines()[:5]],
                         ["no report (exit 1)", "error reported (exit 0)", "no report (exit 0)", "empty answer", None])

    def test_silent_client_is_cut_and_leaves_no_process(self):
        (self.dir / "plan.txt").write_text("hang")
        start = time.monotonic()
        with unittest.mock.patch.dict(os.environ, self.env):
            self.assertEqual(server_check.ask(str(self.client), "m", "", str(self.dir), 1), "no answer in 1 s")
        self.assertLess(time.monotonic() - start, 15)
        found = subprocess.run(["pgrep", "-f", str(self.client)], capture_output=True, text=True).stdout
        self.assertEqual(found, "")

    def test_missing_client_is_a_cause_not_a_crash(self):
        self.assertIn("client not started", server_check.ask(str(self.dir / "absent"), "", "", str(self.dir), 1))

    def test_each_question_has_its_own_folder(self):
        self.launch("ok", "-w", "60")
        folders = (self.dir / "asked").read_text().splitlines()
        self.assertEqual((len(folders), len(set(folders))), (4, 4))

    def test_bad_option_is_refused_before_anything(self):
        for value in ("0", "-5", "soon", "1.5"):
            with self.subTest(value=value):
                r, run = self.launch("ok", "-w", value, code=2)
                self.assertEqual((r.returncode, run), (2, None))
        r, run = self.launch("ok", "-w", "60", kind="p1_09", code=2)
        self.assertEqual((r.returncode, run), (2, None))
        r = subprocess.run(["bash", str(HERE / "run/series.sh"), "-M", "m", "-C", "H02", "-n", "1", "-R", "1", "-S", "1", "-o", str(self.dir / "s"),
                            "-P", str(HERE / "USAGE.md"), "-w", "soon"], capture_output=True, text=True, env=self.env)
        self.assertEqual((r.returncode, (self.dir / "s").exists()), (2, False), r.stderr)

    def test_series_stops_at_the_first_campaign_without_an_answer(self):
        """In a clean copy with a commit of its own: the second campaign must not start."""
        repo = self.dir / "repo"
        (repo / "campaigns/run").mkdir(parents=True)
        for name in ("lib.sh", "series.sh"):
            (repo / "campaigns/run" / name).write_text((HERE / "run" / name).read_text())
        for f in HERE.glob("*.py"):  # whatever the summary imports
            (repo / "campaigns" / f.name).write_text(f.read_text())
        for name in ("ONE", "TWO"):
            (repo / f"campaigns/run/{name}.sh").write_text(
                LAUNCHER.format(lib=repo / "campaigns/run/lib.sh", log=self.dir / "ran", kind="cases").replace('"FAKE"', f'"{name}"', 1))
        (repo / "protocol.md").write_text("p")
        (repo / ".gitignore").write_text("__pycache__/\n")
        git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        for args in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "t"]):
            subprocess.run([*git, *args], check=True, capture_output=True)
        (self.dir / "plan.txt").write_text("ok error")
        r = subprocess.run(["bash", str(repo / "campaigns/run/series.sh"), "-M", "m", "-C", "ONE TWO", "-n", "1", "-R", "1", "-S", "1", "-w", "1",
                            "-o", str(self.dir / "out"), "-P", str(repo / "protocol.md"), "-c", str(self.client)],
                           capture_output=True, text=True, env=self.env | {"CAMPAIGN_PROBE_PAUSE": "2"})
        log = next((self.dir / "out").glob("series-*/series.log")).read_text()
        self.assertEqual(r.returncode, 5, log[-900:] + r.stderr[-600:])
        self.assertIn("STOPPED r1 m ", log)
        self.assertEqual(len([d for d in (self.dir / "out").iterdir() if d.name in ("ONE", "TWO")]), 1)


if __name__ == "__main__":
    unittest.main()
