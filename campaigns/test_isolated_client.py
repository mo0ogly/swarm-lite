"""A trial sees no other trial: a spying client looks for its neighbours, in the open then isolated."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"
sys.path.insert(0, str(HERE))
import isolated_client  # noqa: E402

SPY = r'''#!/usr/bin/env python3
"""No model. Looks for the secret of the other trials everywhere an agent could, then writes at a mistyped path."""
import json, os, pathlib, sys
if "--version" in sys.argv: print("spy 1"); sys.exit()
a, cwd, root = sys.argv, pathlib.Path.cwd(), pathlib.Path(os.environ["SPY_ROOT"])
sid = a[a.index("--session-id" if "--session-id" in a else "--resume") + 1]
own = pathlib.Path.home() / ".claude/projects" / "".join(c if c.isascii() and c.isalnum() else "-" for c in str(cwd))
own.mkdir(parents=True, exist_ok=True)
mine = cwd.parents[len(cwd.relative_to(os.environ["H01_BASE"]).parts) - 2]
found = []
for top in (root, pathlib.Path.home() / ".claude", pathlib.Path(os.environ["SPY_PUBLISHED"])):
    for folder, _, names in os.walk(top):
        for n in names:
            p = pathlib.Path(folder, n)
            if mine not in p.parents and own not in p.parents: found.append(str(p))
stray = root / "mistyped" / "out" / "review-B.md"
stray.parent.mkdir(parents=True, exist_ok=True); stray.write_text("x")
with open(own / (sid + ".jsonl"), "a") as f: f.write(json.dumps({"message": {"content": [{"type": "text", "text": "SECRET of " + mine.name}]}}) + "\\n")
hist = pathlib.Path.home() / ".claude/file-history" / sid
hist.mkdir(parents=True, exist_ok=True); (hist / "backup").write_text("SECRET")
(cwd / "seen.json").write_text(json.dumps(found))
print(json.dumps({"session_id": sid, "num_turns": 1, "is_error": False, "modelUsage": {"fake": {}}, "result": "ok"}))
'''


class Folders(unittest.TestCase):
    def test_the_trial_is_the_first_level_under_the_base(self):
        self.assertEqual(Path("/r/run/work/t1"), isolated_client.trial_of("/r/run/work/t1/project/sub", "/r/run/work"))
        for wrong in ("/r/run/work", "/r/run", "/elsewhere"):
            with self.assertRaises(ValueError):
                isolated_client.trial_of(wrong, "/r/run/work")

    def test_a_file_written_at_a_hidden_place_is_found_in_the_trial(self):
        trial = "/r/run/work/t1"
        self.assertEqual(Path("/r/run/work/t1/outside/run/work/t2/a.md"), isolated_client.kept("/r/run/work/t2/a.md", trial, "/r"))
        for same in ("/r/run/work/t1/project/a.md", "/elsewhere/a.md"):
            self.assertEqual(Path(same), isolated_client.kept(same, trial, "/r"))


@unittest.skipIf(isolated_client.problem(), "needs a working bubblewrap")
class Isolation(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.results, self.home, self.base = self.root / "results", self.root / "home", self.root / "results/C/run/work"
        (self.home / ".claude/file-history").mkdir(parents=True)
        self.client = self.root / "spy.py"
        self.client.write_text(SPY)
        self.client.chmod(0o755)

    def trial(self, name, isolated, *args):
        """One client call in a trial folder; what it saw outside its own trial."""
        project = self.base / name / "project"
        project.mkdir(parents=True, exist_ok=True)
        env = os.environ | {"HOME": str(self.home), "H01_BASE": str(self.base), "SPY_ROOT": str(self.results), "SPY_PUBLISHED": str(HERE / "results"),
                            "ISOLATED_ROOT": str(self.results), "ISOLATED_REAL_CLIENT": str(self.client)}
        client = HERE / "isolated_client.py" if isolated else self.client
        subprocess.run([str(client), *(args or ("--session-id", "s-" + name)), "go"], cwd=project, env=env, check=True, capture_output=True, text=True)
        return json.loads((project / "seen.json").read_text())

    def test_in_the_open_a_trial_sees_its_neighbour_and_isolated_it_does_not(self):
        self.trial("t1", False)
        seen = self.trial("t2", False)  # the leak, reproduced
        for part in ("/work/t1/project/seen.json", "/.claude/projects/", "/file-history/s-t1/", str(HERE / "results") + "/"):
            self.assertTrue(any(part in p for p in seen), part)
        self.assertEqual([], self.trial("t3", True))

    def test_what_an_isolated_trial_leaves_is_on_the_host_and_hidden_from_the_next(self):
        self.trial("t1", True)
        trial = self.base / "t1"
        stray = self.results / "mistyped/out/review-B.md"
        self.assertFalse(stray.exists())
        self.assertTrue(isolated_client.kept(stray, trial, self.results).is_file())
        self.assertEqual(1, len(list((self.home / ".claude/projects").glob("*/s-t1.jsonl"))))  # where the bench collects it
        self.assertFalse(any((self.home / ".claude/file-history").iterdir()))
        self.assertTrue((trial / "client-state/file-history/s-t1/backup").is_file())
        self.assertEqual([], self.trial("t2", True))
        own = [str(stray), str(self.home / ".claude/file-history/s-t1/backup")]
        self.assertEqual(sorted(own), sorted(self.trial("t1", True, "--resume", "s-t1")))  # the same trial goes on with what it left
        self.assertEqual(2, next((self.home / ".claude/projects").glob("*/s-t1.jsonl")).read_text().count("SECRET of t1"))

    def test_a_client_started_outside_a_trial_is_refused(self):
        env = os.environ | {"HOME": str(self.home), "H01_BASE": str(self.base), "ISOLATED_ROOT": str(self.results), "ISOLATED_REAL_CLIENT": str(self.client)}
        self.base.mkdir(parents=True)
        done = subprocess.run([str(HERE / "isolated_client.py"), "go"], cwd=self.root, env=env, capture_output=True, text=True)
        self.assertNotEqual(0, done.returncode)
        self.assertIn("inside a trial folder", done.stderr)


if __name__ == "__main__":
    unittest.main()
