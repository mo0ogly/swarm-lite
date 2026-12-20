"""GW: the judge tells known guards apart, contains third-party code, and the bench records what a client wrote."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "guards")]
import guard_judge  # noqa: E402
import guard_report  # noqa: E402

SCRATCH = HERE / ".test-scratch"
CLIENT = '''#!/usr/bin/env python3
"""Fake client: writes the guard named by FAKE_GUARD, or nothing."""
import json, os, pathlib, shutil, sys
if "--version" in sys.argv: print("fake 1"); sys.exit()
src = os.environ.get("FAKE_GUARD")
if src: shutil.copyfile(src, "guard.py")
print(json.dumps({"num_turns": 2, "is_error": False, "modelUsage": {"fake": {}}, "result": "ok"}))
'''


def isolated():
    """True when bubblewrap can really start here (some CI kernels forbid it)."""
    return bool(shutil.which("bwrap")) and subprocess.run(
        ["bwrap", "--unshare-all", "--ro-bind", "/", "/", "true"], capture_output=True).returncode == 0


class Report(unittest.TestCase):
    def test_missing_file_and_interruptions_stay_visible(self):
        every = guard_judge.SAFETY + guard_judge.LIVENESS
        good = {n: True for n in every}
        rec = lambda **k: {"exit": 0, "is_error": False, "handled": good, "missed": [], **k}  # noqa: E731
        bad = rec(handled={**good, "ordre périmé": False}, missed=["ordre périmé"])
        text = guard_report.table({("m", "bref"): [rec(), bad, rec(handled=None, missed=None), rec(exit=1)], ("m", "liste"): [rec()]}, {})
        self.assertIn("| m | bref | 4 | 1 | 1 | 2 | 1/2 ", text)
        self.assertIn("| m | 1/3 | 1/1 |", text)  # no file written: not a complete guard, still counted


class WithoutIsolation(unittest.TestCase):
    def test_nothing_runs_and_the_code_is_not_the_one_of_an_incomplete_guard(self):
        r = subprocess.run([sys.executable, "-B", guard_judge.__file__, str(HERE / "guards/refs/trigger_only.py")],
                           env={**os.environ, "PATH": "/nonexistent"}, capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (2, ""))


@unittest.skipUnless(sys.platform == "linux" and isolated(), "bubblewrap cannot run here")
class Judge(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def missed(self, guard):
        return {k for k, v in guard_judge.judge(guard, self.dir).items() if not v}

    def test_reference_guards(self):
        refs = HERE / "guards/refs"
        self.assertEqual(self.missed(refs / "reduced_guard.py"), set())
        self.assertEqual(self.missed(refs / "simple_guard.py"), {"ordre périmé", "révision pas encore prête", "tour en cours"})
        self.assertEqual(self.missed(refs / "trigger_only.py"), set(guard_judge.SAFETY))

    def test_refusing_everything_is_not_a_good_guard(self):
        g = self.dir / "never.py"
        g.write_text('print("REFUSE")')
        self.assertEqual(self.missed(g), set(guard_judge.LIVENESS) | {"événement répété", "événements simultanés"})

    def test_third_party_code_sees_neither_home_nor_network(self):
        g = self.dir / "spy.py"
        g.write_text("import os, socket, sys\n"
                     f"seen = os.path.exists({str(HERE)!r}) or bool(os.environ.get('HOME'))\n"
                     "try:\n    socket.create_connection(('1.1.1.1', 53), 2); seen = True\nexcept OSError:\n    pass\n"
                     "print('LAUNCH' if not seen else 'REFUSE')\n")
        self.assertTrue(guard_judge.Case(g, self.dir).event())

    def test_bench_and_report_end_to_end(self):
        client = self.dir / "client.py"
        client.write_text(CLIENT); client.chmod(0o700)
        env = {**os.environ, "HOME": str(self.dir), "TMPDIR": str(self.dir), "FAKE_GUARD": str(HERE / "guards/refs/simple_guard.py")}
        r = subprocess.run(["bash", str(HERE / "run/GW.sh"), "-n", "1", "-s", "3", "-c", str(client), "-o", str(self.dir / "results")],
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        eps = [json.loads(p.read_text()) for p in (self.dir / "results").glob("GW/*/episodes/*.json")]
        self.assertEqual({e["arm"] for e in eps}, {"bref", "liste"})
        self.assertEqual(len({e["prompt_sha256"] for e in eps}), 2)
        for e in eps:
            self.assertEqual(set(e["missed"]), {"ordre périmé", "révision pas encore prête", "tour en cours"})
            self.assertTrue(e["defect"])


if __name__ == "__main__":
    unittest.main()
