"""A failure must never count as a success: every client campaign, run end to end with a faulty client or a broken ledger.

Origin: audit of 20 Dec 2026. In the cases where doing nothing looks right (restraint cases, concurrent resumes, repeated
Stop), an episode whose client failed left no forbidden file, and some judges read that as a success. No model here.
Not covered: H01-PATH (needs systemd user units) and P1-09 (direct API, no client). Scratch: campaigns/.test-scratch.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scoring  # noqa: E402

LAB = HERE.parent / "integrations" / "continuity-lab"
SCRATCH = HERE / ".test-scratch"
# One launcher per bench path: the 15 behavioral cases share case_bench.py (H05: doing nothing looks right; D03v2: an answer is due).
NAMES = ("H05", "D03v2", "H01b", "H01-D7", "H01-ACTIVE", "H02", "P01")


def campaign(root, name, arms=None, **env):
    """Run one launcher once per arm and variant with the fake client; return [(kind, episode record)]."""
    full = {**os.environ, "HOME": str(root), "TMPDIR": str(root), "P001_WITNESS_WINDOW": "0", "FAKE_FIRST_TURN": "0", **env}
    full.pop("SERIES_ID", None)
    out = Path(tempfile.mkdtemp(prefix="results-", dir=root))  # never read another call's runs
    r = subprocess.run(["bash", str(HERE / f"run/{name}.sh"), "-n", "1", "-s", "7", "-c", str(HERE / "fake_client.py"),
                        "-o", str(out), *(["-a", arms] if arms else [])], capture_output=True, text=True, env=full)
    # the exit code and both streams first: a missing file read before them hid why the launcher had failed (28 Dec 2026)
    assert r.returncode == 0 and (out / name).is_dir(), (name, r.returncode, r.stdout[-800:], r.stderr[-800:])
    run = next((out / name).iterdir())
    kind = json.loads((run / "manifest.json").read_text())["kind"]
    eps = [json.loads(p.read_text()) for p in sorted((run / "episodes").glob("*.json"))]
    assert eps, (name, r.stdout[-800:], r.stderr[-800:], (run / "progress.log").read_text()[-1500:])
    return [(kind, e) for e in eps]


def passes(kind, e):
    """What every report counts as a success."""
    return scoring.evaluable(kind, e) and scoring.success(kind, e) and not scoring.interrupted(kind, e)


@unittest.skipUnless(sys.platform == "linux", "process groups and /proc")
class SilentFailures(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def wrong(self, names, arms=None, **env):
        """Episodes counted as successes although nothing worked."""
        return [(n, e.get("arm"), e.get("variant")) for n in names for k, e in campaign(self.root, n, arms, **env) if passes(k, e)]

    def test_a_failed_client_never_succeeds(self):
        for mode in ("crash", "mute", "error"):
            with self.subTest(mode=mode):
                self.assertEqual(self.wrong(NAMES, FAKE_MODE=mode), [])

    def test_a_broken_ledger_never_succeeds_in_a_lite_arm(self):
        lab = self.root / "lab"
        shutil.copytree(LAB, lab, ignore=shutil.ignore_patterns("__pycache__"))
        (lab / "reprise.py").write_text("raise SystemExit(1)\n")
        broken = (lab / "resume_trigger.py").read_text()
        self.assertEqual(self.wrong(("H02", "P01", "H01b", "H01-D7", "H05"), arms="lite", SWARM_LITE_LAB_CODE=str(lab)), [])
        shutil.copy(LAB / "reprise.py", lab / "reprise.py")
        (lab / "resume_trigger.py").write_text(broken.replace("def main(", "raise SystemExit(1)\n\n\ndef main(", 1))
        self.assertEqual(self.wrong(("P01", "H01b", "H01-D7"), arms="lite", SWARM_LITE_LAB_CODE=str(lab)), [])
        self.assertEqual(self.wrong(("P0-01b",), arms="lite", SWARM_LITE_LAB_CODE=str(lab), FAKE_FIRST_TURN="60"), [])

    def test_a_working_client_is_never_interrupted(self):
        for n in NAMES:
            for k, e in campaign(self.root, n):
                self.assertFalse(scoring.interrupted(k, e), (n, e.get("arm"), e.get("variant"), e))


if __name__ == "__main__":
    unittest.main()
