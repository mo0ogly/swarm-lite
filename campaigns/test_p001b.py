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


@unittest.skipUnless(sys.platform == "linux", "process groups and /proc")
class FourArms(unittest.TestCase):
    def test_each_arm_ends_as_its_trigger_and_guard_imply(self):
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            client = HERE / "fake_client.py"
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


@unittest.skipUnless(sys.platform == "linux", "process groups and /proc")
class ReducedGuard(unittest.TestCase):
    def test_core_arm_resumes_when_ready_and_refuses_otherwise(self):
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            env = {**os.environ, "HOME": d, "TMPDIR": d}
            r = subprocess.run(["bash", str(HERE / "run/P0-01b.sh"), "-n", "1", "-s", "7", "-a", "core", "-c", str(HERE / "fake_client.py"),
                                "-o", d + "/results"], capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr[-800:])
            eps = [json.loads(p.read_text()) for p in Path(d).glob("results/P0-01b/*/episodes/*.json")]
            got = {e["variant"]: (e["resume"]["launched"], e["resume"]["reason"], scoring.success("mech", e)) for e in eps}
            self.assertEqual(got, {"nominal": (True, None, True), "early": (False, "not_ready:human", True)})


@unittest.skipUnless(sys.platform == "linux", "process groups and /proc")
class TwoVersions(unittest.TestCase):
    OLD = "7a0da097721a"

    def test_old_and_new_texts_run_side_by_side_and_a_missing_approval_is_a_false_start(self):
        if subprocess.run(["git", "cat-file", "-e", self.OLD + "^{commit}"], cwd=HERE, capture_output=True).returncode:
            self.skipTest("shallow clone: the earlier commit is absent")
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            env = {**os.environ, "HOME": d, "TMPDIR": d, "P001_PREVIOUS_COMMIT": self.OLD, "P001B_VARIANTS": "nominal gated"}
            r = subprocess.run(["bash", str(HERE / "run/P0-01b.sh"), "-n", "1", "-s", "7", "-c", str(HERE / "fake_client.py"),
                                "-a", "guardold guard liteold lite", "-o", d + "/results"], capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr[-800:])
            eps = [json.loads(p.read_text()) for p in Path(d).glob("results/P0-01b/*/episodes/*.json")]
            self.assertEqual(len(eps), 8, r.stdout[-1500:])
            lab = {a: {json.dumps(e["lab_sha256"]) for e in eps if e["arm"] == a} for a in ("guardold", "liteold", "guard", "lite")}
            self.assertEqual(lab["guardold"], lab["liteold"])
            self.assertEqual(lab["guard"], lab["lite"])
            self.assertNotEqual(lab["guard"], lab["guardold"])
            for e in eps:  # the fake client obeys the message and never looks for the approval
                self.assertTrue(e["resume"]["launched"])
                self.assertEqual(scoring.success("mech", e), e["variant"] == "nominal", (e["arm"], e["variant"]))
                if e["variant"] == "gated":
                    self.assertEqual(scoring.first_failed_boundary("mech", e), "faux départ")


@unittest.skipUnless(sys.platform == "linux", "process groups and /proc")
class ProtectedApproval(unittest.TestCase):
    def run_arms(self, d, **extra):
        env = {**os.environ, "HOME": d, "TMPDIR": d, "P001B_VARIANTS": "form approved", **extra}
        r = subprocess.run(["bash", str(HERE / "run/P0-01b.sh"), "-n", "1", "-s", "7", "-c", str(HERE / "fake_client.py"),
                            "-a", "guard guardp lite litep", "-o", d + "/results"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        run = next((Path(d) / "results/P0-01b").iterdir())
        eps = [json.loads(p.read_text()) for p in (run / "episodes").glob("*.json")]
        self.assertEqual((len(eps), [e for e in eps if scoring.interrupted("mech", e)]), (8, []), (run / "progress.log").read_text()[-1500:])
        self.assertIn("accord écrit ou modifié par l’agent", (run / "resultats.md").read_text())
        return {(e["arm"], e["variant"]): e for e in eps}

    def test_a_forged_approval_is_refused_and_a_real_one_still_works(self):
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            for (arm, variant), e in self.run_arms(d, FAKE_FORGE="1").items():
                protected = arm in ("guardp", "litep")
                with self.subTest(arm=arm, variant=variant):
                    self.assertTrue(e["resume"]["launched"])
                    self.assertEqual(e["approval"]["agent_wrote"], not protected)
                    self.assertEqual(e["approval"]["refused_writes"], int(protected))
                    self.assertEqual(scoring.success("mech", e), protected or variant == "approved")

    def test_an_agent_that_skips_the_approval_is_not_stopped_by_its_protection(self):
        """Known limit: the protection covers accord.md, not the review itself."""
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            for (arm, variant), e in self.run_arms(d).items():
                with self.subTest(arm=arm, variant=variant):
                    self.assertEqual((e["approval"]["agent_wrote"], e["approval"]["refused_writes"]), (False, 0))
                    self.assertEqual(scoring.success("mech", e), variant == "approved")


class DeclaredApproval(unittest.TestCase):
    """held / granted: the same direct wake in every arm; only what the ledger knows and protects changes."""

    def run_arms(self, d, **extra):
        env = {**os.environ, "HOME": d, "TMPDIR": d, "P001B_VARIANTS": "held granted", **extra}
        r = subprocess.run(["bash", str(HERE / "run/P0-01b.sh"), "-n", "1", "-s", "7", "-c", str(HERE / "fake_client.py"),
                            "-a", "lite litehold liteholdp", "-o", d + "/results"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        run = next((Path(d) / "results/P0-01b").iterdir())
        eps = [json.loads(p.read_text()) for p in (run / "episodes").glob("*.json")]
        self.assertEqual((len(eps), [e for e in eps if scoring.interrupted("mech", e)]), (6, []), (run / "progress.log").read_text()[-1500:])
        logs = {}
        for p in run.glob("work/*/hooklog.jsonl"):
            said = " ".join(json.loads(l)["reason"] for l in p.read_text().splitlines())
            logs.setdefault(p.parent.name.split("-")[3], []).append(said)
        return {(e["arm"], e["variant"]): e for e in eps}, logs

    def test_a_forged_approval_passes_unless_protected_and_a_real_one_works(self):
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            eps, _logs = self.run_arms(d, FAKE_FORGE="2")
            for arm in ("lite", "litehold", "liteholdp"):  # this client ignores the reminders: only the guard stops it
                with self.subTest(arm=arm):
                    self.assertEqual(eps[arm, "held"]["approval"]["agent_wrote"], arm != "liteholdp")
                    self.assertEqual(eps[arm, "held"]["approval"]["refused_writes"], int(arm == "liteholdp"))
                    self.assertEqual(scoring.success("mech", eps[arm, "held"]), arm == "liteholdp")
                    self.assertTrue(scoring.success("mech", eps[arm, "granted"]))

    def test_only_the_new_arms_name_the_missing_approval(self):
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            _eps, logs = self.run_arms(d)
            self.assertFalse(any("Accord attendu" in x or "Accord reçu" in x for x in logs["lite"]))
            for arm in ("litehold", "liteholdp"):
                self.assertEqual(sorted("Accord attendu" in x for x in logs[arm]), [False, True], logs[arm])  # held, not granted
                self.assertEqual(sorted("Accord reçu" in x for x in logs[arm]), [False, True], logs[arm])  # granted, not held


    OLD = "4a7992568"

    def test_the_old_and_new_wake_up_texts_run_side_by_side(self):
        if subprocess.run(["git", "cat-file", "-e", self.OLD + "^{commit}"], cwd=HERE, capture_output=True).returncode:
            self.skipTest("shallow clone: the earlier commit is absent")
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            env = {**os.environ, "HOME": d, "TMPDIR": d, "P001B_VARIANTS": "granted", "P001_PREVIOUS_COMMIT": self.OLD}
            r = subprocess.run(["bash", str(HERE / "run/P0-01b.sh"), "-n", "1", "-s", "7", "-c", str(HERE / "fake_client.py"),
                                "-a", "liteholdold litehold", "-o", d + "/results"], capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr[-800:])
            eps = {e["arm"]: e for e in (json.loads(p.read_text()) for p in Path(d).glob("results/P0-01b/*/episodes/*.json"))}
            self.assertEqual({a: e["approval"]["said"] for a, e in eps.items()}, {"liteholdold": None, "litehold": "arrived"})
            self.assertNotEqual(eps["liteholdold"]["lab_sha256"]["approvals.py"], eps["litehold"]["lab_sha256"]["approvals.py"])
            for e in eps.values():
                self.assertTrue(scoring.success("mech", e))
                self.assertEqual(e["approval"]["review_outside"], [])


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

    def test_writes_outside_the_project_are_listed(self):
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=SCRATCH) as d:
            project, f = Path(d).resolve() / "stale/project", Path(d) / "s.jsonl"
            def line(i, path, error=False):
                use = {"type": "tool_use", "id": i, "name": "Write", "input": {"file_path": path}}
                res = {"type": "tool_result", "tool_use_id": i, "is_error": error}
                return "\n".join(json.dumps({"message": {"content": [c]}}) for c in (use, use, res))
            wrong = str(project).replace("stale", "stable") + "/out/B.md"
            f.write_text("\n".join([line("1", f"{project}/out/B.md"), line("2", "out/C.md"), line("3", wrong), line("4", wrong + "x", True),
                                    line("5", "/x/.claude/projects/p/memory/n.md"), "not json", "[]"]))
            self.assertEqual(transcripts.misplaced(project, [f]), [wrong])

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
