"""Pause and resume on real systemd user units with made-up series: no model, no real campaign, units named lqtest-*.

Usage: LQ_TEST_DIR=<private folder on a mounted disk> python3 -B test_pause_queue.py
"""
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE / "series_queue" if (HERE / "series_queue").is_dir() else HERE
BASE = os.environ.get("LQ_TEST_DIR")
BENCH = '''import json, sys, time
i, folder = sys.argv[1], sys.argv[2]
with open(folder + "/../started.txt", "a") as f: f.write(i + "\\n")
time.sleep(1.5)
json.dump({"i": i}, open(f"{folder}/{i}.json", "w"))
'''
SHELL = '''set -u
for i in 1 2 3 4 5 6 7 8; do python3 -I -B "$1/fake_bench.py" $i "$2/episodes"; done
echo "T END rc=0 $(date '+%F %T')"
'''
WAITER = '''while systemctl --user is-active -q "$1"; do sleep .2; done; touch "$2"; sleep 30
'''
V3 = '''import json, pathlib, subprocess, sys, time
out = pathlib.Path(sys.argv[2]).parent / "V3"; out.mkdir()
for i in range(8):
    (out / f"reserved-{i}.json").write_text("{}"); (out / str(i)).mkdir()
    subprocess.run([sys.executable, "-c", "import time; print('x' * 200000); time.sleep(1)"], capture_output=True, timeout=20, check=True)
    (out / str(i) / "record.json").write_text("{}")
    time.sleep(.4)
'''


def ctl(*a):
    return subprocess.run(["systemctl", "--user", *a], capture_output=True, text=True).stdout.strip()


@unittest.skipUnless(BASE, "LQ_TEST_DIR is needed: a private folder on a mounted disk, with systemd user units")
class Pause(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="t-", dir=BASE))
        self.prefix = f"lqtest-{self.d.name[2:]}-".lower().replace("_", "x")
        self.home, self.tree, self.out = self.d / "queue", self.d / "tree", self.d / "out/C/run"
        self.home.mkdir()
        self.tree.mkdir()
        (self.out / "episodes").mkdir(parents=True)
        for f in ("lite_queue.py", "pause_queue.py"):
            shutil.copy(CODE / f, self.home / f)
        for name, text in {"fake_bench.py": BENCH, "play.sh": SHELL, "wait.sh": WAITER, "p002_v3_queue.py": V3}.items():
            (self.tree / name).write_text(text)
        g = ["git", "-C", str(self.tree), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        for c in (["init", "-q"], ["add", "."], ["commit", "-qm", "t"]):
            subprocess.run(g + c, check=True)
        self.commit = subprocess.run(g + ["rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        client = self.d / "client"
        client.write_text("c")
        self.conf = {"volume": dict(zip(("path", "uuid"), subprocess.run(["findmnt", "-no", "TARGET,UUID", "-T", BASE], capture_output=True, text=True, check=True).stdout.split())), "chain": str(self.d),
                     "unit_prefix": self.prefix, "client": {"path": str(client), "sha256": hashlib.sha256(b"c").hexdigest()},
                     "series": [{"name": "a", "tag": "T", "commit": self.commit, "tree": str(self.tree), "outputs": [str(self.d / "out")], "total": 8}]}
        (self.home / "queue.json").write_text(json.dumps(self.conf))

    def tearDown(self):
        for u in ctl("list-units", "--all", self.prefix + "*", "--no-legend", "--plain").splitlines():
            ctl("thaw", u.split()[0])
            ctl("kill", "-s", "KILL", u.split()[0])

    def unit(self, name, *command):
        subprocess.run(["systemd-run", "--user", "-q", "--collect", f"--unit={self.prefix}{name}", *map(str, command)], check=True)

    def series(self):
        self.unit("a", "/usr/bin/bash", self.tree / "play.sh", self.tree, self.out)
        self.until(lambda: self.started() >= 1)

    def queue(self, *a, **k):
        env = {k: v for k, v in os.environ.items() if k != "LITE_QUEUE_CONF"}
        return subprocess.run([sys.executable, "-IB", str(self.home / "lite_queue.py"), *a], capture_output=True, text=True, env=env, timeout=60, **k)

    def until(self, test, seconds=20):
        end = time.time() + seconds
        while not test():
            self.assertLess(time.time(), end, "took too long")
            time.sleep(.05)

    def started(self):
        f = self.out / "started.txt"
        return len(f.read_text().split()) if f.exists() else 0

    def recorded(self):
        return len(list((self.out / "episodes").glob("*.json")))

    def freezer(self, name):
        return ctl("show", self.prefix + name, "-p", "FreezerState", "--value")

    def test_pause_between_two_trials_then_resume_without_loss(self):
        self.series()
        self.unit("b", "/usr/bin/bash", self.tree / "wait.sh", self.prefix + "a", self.d / "b-ran")
        done = self.queue("pause")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        n = self.recorded()
        self.assertEqual((n, self.freezer("a"), self.freezer("b")), (self.started(), "frozen", "frozen"))
        time.sleep(3)  # two trials long
        self.assertEqual((self.recorded(), self.started()), (n, n))
        self.assertIn("PAUSED", self.queue("status").stdout)
        self.assertEqual(self.queue("pause").returncode, 0)  # may be repeated
        self.assertEqual(self.queue("check").returncode, 0)
        done = self.queue("resume")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertFalse((self.home / "hold").exists())
        self.until(lambda: self.recorded() == 8, 30)
        self.assertEqual((self.out / "started.txt").read_text().split(), [str(i) for i in range(1, 9)])  # each once, in order
        self.until(lambda: (self.d / "b-ran").exists())
        self.assertNotEqual(self.queue("resume").returncode, 0)  # not paused any more

    def test_resume_refuses_what_changed_and_leaves_the_pause(self):
        self.series()
        self.assertEqual(self.queue("pause").returncode, 0)
        extra = self.out / "episodes/extra.json"
        dirty = self.tree / "dirty"
        for file, word in ((extra, "records"), (dirty, "frozen copy")):
            file.write_text("{}")
            done = self.queue("resume")
            self.assertIn(word, done.stderr)
            self.assertEqual((done.returncode, self.freezer("a"), (self.home / "hold").exists()), (1, "frozen", True))
            file.unlink()
        (self.home / "queue.json").write_text(json.dumps(self.conf | {"min_free_gib": {"main": 10 ** 9}}))
        self.assertIn("GiB free on /,", self.queue("resume").stderr)
        (self.home / "queue.json").write_text(json.dumps(self.conf))
        (self.d / "client").write_text("other")
        self.assertIn("client", self.queue("resume").stderr)
        (self.d / "client").write_text("c")
        self.unit("z", "/usr/bin/sleep", "30")
        self.assertIn("runs although", self.queue("resume").stderr)
        ctl("stop", self.prefix + "z")
        ctl("thaw", self.prefix + "a")
        self.assertIn("no longer frozen", self.queue("resume").stderr)

    def test_an_interrupted_pause_puts_everything_back(self):
        self.series()
        self.unit("b", "/usr/bin/sleep", "60")
        p = subprocess.Popen([sys.executable, "-IB", str(self.home / "lite_queue.py"), "pause"], stdout=subprocess.PIPE, text=True)
        while "no new trial" not in p.stdout.readline():
            pass
        p.send_signal(signal.SIGTERM)
        self.assertIn("put back", p.communicate(timeout=20)[0])
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual((self.freezer("a"), self.freezer("b"), (self.home / "hold").exists()), ("running", "running", False))
        n = self.started()
        self.until(lambda: self.started() > n)

    def test_a_killed_pause_is_refused_then_done_again(self):
        self.series()
        p = subprocess.Popen([sys.executable, "-IB", str(self.home / "lite_queue.py"), "pause"], stdout=subprocess.PIPE, text=True)
        while "no new trial" not in p.stdout.readline():
            pass
        p.kill()
        p.communicate()
        self.assertIn("not recorded as finished", self.queue("resume").stderr)
        self.assertEqual(self.queue("pause").returncode, 0)
        self.assertEqual(self.queue("resume").returncode, 0)
        self.until(lambda: self.recorded() == 8, 30)
        self.assertEqual(self.started(), 8)

    def test_v3_is_frozen_between_two_trials(self):
        plan = self.d / "v3/plan.json"
        plan.parent.mkdir()
        self.unit("v3", sys.executable, self.tree / "p002_v3_queue.py", "wait", plan, "0")
        out = plan.parent / "V3"
        self.until(lambda: (out / "reserved-1.json").exists())
        done = self.queue("pause")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        state = lambda: (len(list(out.glob("reserved-*"))), len(list(out.glob("*/record.json"))))
        a, b = state()
        self.assertEqual((a, self.freezer("v3")), (b, "frozen"))
        time.sleep(2)
        self.assertEqual(state(), (a, b))
        self.assertEqual(self.queue("resume").returncode, 0)
        self.until(lambda: state() == (8, 8), 30)

    def test_after_a_reboot_the_list_of_series_is_kept(self):
        self.series()
        self.unit("v", "/usr/bin/sleep", "60")
        self.assertEqual(self.queue("pause").returncode, 0)
        hold = self.home / "hold"
        for u in "av":  # as after a reboot: no unit left, another boot
            ctl("thaw", self.prefix + u)
            ctl("kill", "-s", "KILL", self.prefix + u)
        self.until(lambda: self.prefix not in ctl("list-units", self.prefix + "*", "--no-legend", "--plain"))
        hold.write_text(json.dumps(json.loads(hold.read_text()) | {"boot": "another"}))
        self.assertIn("nothing is started", self.queue("start").stdout)
        self.assertEqual(self.queue("pause").returncode, 0)  # paused again after the reboot: the list survives
        done = self.queue("resume")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn(f"TO DO BY HAND, {self.prefix}v.service", done.stdout)
        self.assertNotIn(f"HAND, {self.prefix}a.service", done.stdout)

    def test_a_disk_unplugged_during_the_pause(self):
        """The frozen programs keep a folder that no longer exists, as after the loss of a mount: they must never go on."""
        (self.d / "again.sh").write_text('for i in 1 2 3 4 5 6 7 8; do [ -e "%s/episodes/$i.json" ] || python3 -I -B "%s/fake_bench.py" $i "%s/episodes"; done; echo "T END rc=0 $(date \'+%%F %%T\')"\n' % (self.out, self.tree, self.out))
        self.conf["series"][0] |= {"launcher": "again.sh", "self_resuming": True}
        (self.home / "queue.json").write_text(json.dumps(self.conf))
        old = self.d / "cwd"
        old.mkdir()
        self.unit("a", "--working-directory=" + str(old), "/usr/bin/bash", self.tree / "play.sh", self.tree, self.out)
        self.until(lambda: self.started() >= 2)
        self.assertEqual(self.queue("pause").returncode, 0)
        n = self.recorded()
        old.rmdir()
        old.mkdir()
        self.assertIn("unplugged", self.queue("check").stdout)
        self.assertEqual(self.freezer("a"), "frozen")  # check changes nothing
        done = self.queue("resume")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertNotIn(self.prefix, ctl("list-units", self.prefix + "*", "--no-legend", "--plain"))
        self.assertEqual((self.recorded(), self.started(), (self.home / "hold").exists()), (n, n, False))
        self.assertEqual(self.queue("start").returncode, 0)
        self.until(lambda: self.recorded() == 8, 30)
        self.assertEqual((self.out / "started.txt").read_text().split(), [str(i) for i in range(1, 9)])  # none played twice

    def lanes(self, **more):
        """Series one (lane 1, stopped by itself), two (lane 1), three (lane 2), four (no lane); each launcher leaves a file."""
        (self.d / "mark.sh").write_text('touch "%s/$1-ran"\n' % self.d)
        (self.d / "one.log").write_text("T STOP: tree 2026-01-01 00:00:00\n")
        base = self.conf["series"][0] | {"launcher": "mark.sh", "outputs": [str(self.d / "none")]}
        self.conf["series"] = [base | {"name": n, "commit": n} | ({"lane": lane} if lane else {}) for n, lane in (("one", 1), ("two", 1), ("three", 2), ("four", None))]
        (self.home / "queue.json").write_text(json.dumps(self.conf))

    def test_a_lane_that_stopped_does_not_stop_the_other(self):
        self.lanes()
        done = self.queue("start")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.until(lambda: (self.d / "three-ran").exists())
        time.sleep(1)
        self.assertEqual(sorted(p.name for p in self.d.glob("*-ran")), ["three-ran"])  # neither the rest of its lane nor the series without a lane

    def test_a_series_waits_for_its_own_lane_and_for_those_without_one(self):
        self.lanes()
        self.conf["series"].insert(0, self.conf["series"][0] | {"name": "zero", "lane": None})
        (self.home / "queue.json").write_text(json.dumps(self.conf))
        ask = "import sys; sys.path.insert(0, sys.argv[1]); import lite_queue as q; print({n: q.waits_for(n) for n in q.SERIES})"
        said = subprocess.run([sys.executable, "-IBc", ask, str(self.home)], capture_output=True, text=True, check=True).stdout
        self.assertEqual(said.strip(), str({"zero": [], "one": ["zero"], "two": ["zero", "one"], "three": ["zero"], "four": ["zero", "one", "two", "three"]}))

    def test_two_series_that_play_at_once_are_paused_without_loss(self):
        other = self.d / "out2/C/run"
        (other / "episodes").mkdir(parents=True)
        self.conf["series"].append(self.conf["series"][0] | {"name": "b", "outputs": [str(self.d / "out2")]})
        (self.home / "queue.json").write_text(json.dumps(self.conf))
        self.unit("b", "/usr/bin/bash", self.tree / "play.sh", self.tree, other)
        self.series()
        count = lambda: [(len((o / "started.txt").read_text().split()), len(list((o / "episodes").glob("*.json")))) for o in (self.out, other)]
        self.until(lambda: (other / "started.txt").exists())
        done = self.queue("pause")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        kept = count()
        self.assertTrue(all(a == b for a, b in kept), kept)
        time.sleep(3)
        self.assertEqual(count(), kept)
        self.assertEqual(self.queue("resume").returncode, 0)
        self.until(lambda: count() == [(8, 8), (8, 8)], 40)

    def test_a_series_cannot_be_paused_twice_at_once(self):
        import fcntl
        with open(self.home / "pause.lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn("in progress", self.queue("pause").stderr)
        self.assertFalse((self.home / "hold").exists())


if __name__ == "__main__":
    unittest.main()
