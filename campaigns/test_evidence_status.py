"""evidence_status: an unpublished run is seen, an unmounted volume is an error, a changed file reaches the right arms only."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evidence_status as es  # noqa: E402

SCRATCH = HERE / ".test-scratch"


class EvidenceStatus(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def run_dir(self, base, name, done=True, **man):
        d = base / name
        d.mkdir(parents=True)
        (d / "manifest.json").write_text(json.dumps({"campaign": "H01", "arms": ["none"], "swarm_lite_dirty": False, **man}))
        if done:
            (d / "resultats.md").write_text("x")
        return d

    def test_finished_and_absent_runs_only(self):
        raw, pub = self.root / "raw-a", self.root / "published"
        lost = self.run_dir(raw, "H01/r1")
        self.run_dir(raw, "H01/r2"); self.run_dir(pub / "raw-a", "H01/r2")
        self.run_dir(raw, "H01/r3", done=False)
        self.assertEqual(es.unpublished([raw], pub), [lost])

    def test_missing_volume_is_not_an_empty_answer(self):
        r = subprocess.run([sys.executable, "-B", str(HERE / "evidence_status.py"), "unpublished", str(self.root / "absent")],
                           capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (2, ""))

    def test_changed_file_reaches_only_the_arms_that_run_it(self):
        lab = self.root / "lab"; lab.mkdir()
        before = {}
        for f in es.TRIGGER | es.HOOKS | {"write_guard.py"}:
            (lab / f).write_text("v1"); before[f] = hashlib.sha256(b"v1").hexdigest()
        man = lambda c, *arms: {"campaign": c, "arms": list(arms), "lab_sha256": before}  # noqa: E731
        self.assertEqual(es.changed(man("H01", "lite"), lab), {"lite": []})  # positive control: nothing changed
        (lab / "stop_gap.py").write_text("v2")
        self.assertEqual(es.changed(man("H01", "lite", "naive"), lab), {"lite": [], "naive": []})  # this bench runs no hook
        self.assertEqual(es.changed(man("P0-01b", "lite", "guard", "liteold"), lab), {"lite": ["stop_gap.py"], "guard": [], "liteold": []})
        (lab / "postcheck.py").write_text("v2")
        self.assertEqual(es.changed(man("P1-09", "B", "D"), lab), {"B": [], "D": ["postcheck.py"]})

    def test_registry_is_readable_and_names_known_files(self):
        rows = es.stale(json.loads((HERE / "studies.json").read_text(encoding="utf-8"))["studies"], HERE / "results", es.LAB)
        self.assertIn(("next", "H01", "none"), {r[:3] for r in rows})
        self.assertNotIn(("next", "P1-09", "D"), {r[:3] for r in rows})  # another study of the same results folder
        for name in set().union(*es.USED.values(), es.TRIGGER, es.HOOKS):
            self.assertTrue((es.LAB / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
