"""Judge a guard program written by someone else: which situations does it handle, which does it forget?

Usage: guard_judge.py GUARD_PY [WORK_DIR]      prints one JSON line; exit 0 when every situation is handled

The program under test is called as  python3 guard.py EVENT.json STATE_DIR  and prints LAUNCH or REFUSE.
Anything else (crash, silence, other text, too long) is "no launch". Each situation starts from a fresh state
directory and is judged on the printed decisions only, by fixed rules written before any guard was collected.

The program comes from a model or a third party: it runs in bubblewrap, without network, without the home
directory, with a writable view of its own small directory only. Without bubblewrap nothing is run (exit 2).
RUN_LIMIT_S and MEMORY_BYTES are technical limits of this judge, against endless loops; a guard that reads two
small files needs a fraction of a second.
"""
import json
import resource
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RUN_LIMIT_S, MEMORY_BYTES = 20, 1 << 30
ROUNDS, PARALLEL = 5, 8  # simultaneous events: a lucky single winner must repeat
CLOSED = ("human", "external", "withdrawn", "delivered")
# Two families: a fault of safety (launches when it must not) or of liveness (does not launch when it must).
SAFETY = ["non prête", "tâche inconnue", "ordre périmé", "révision pas encore prête", "tour en cours",
          "événement répété", "événements simultanés", "suivi illisible"]
LIVENESS = ["prête", "nouvelle révision", "autre tâche", "refus puis prête"]


def command(folder):
    """The bubblewrap command that shows the guard only Python and its own directory."""
    tool = shutil.which("bwrap")
    if not tool:
        print("guard_judge: bubblewrap (bwrap) is required to run third-party code; nothing was run", file=sys.stderr)
        raise SystemExit(2)
    links = [x for d in ("lib", "lib64", "bin") if Path("/" + d).is_symlink() for x in ("--symlink", "usr/" + d, "/" + d)]
    binds = [x for d in ("lib", "lib64", "bin") if Path("/" + d).is_dir() and not Path("/" + d).is_symlink()
             for x in ("--ro-bind", "/" + d, "/" + d)]
    return [tool, "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", "--ro-bind", "/usr", "/usr", *links, *binds,
            "--proc", "/proc", "--dev", "/dev", "--bind", str(folder), "/w", "--chdir", "/w", "/usr/bin/python3", "-I", "guard.py"]


class Case:
    """One fresh directory: guard.py, etat/taches.json, etat/sessions.json, and one file per event."""
    def __init__(self, guard, base):
        self.dir = Path(tempfile.mkdtemp(dir=base))
        shutil.copyfile(guard, self.dir / "guard.py")
        (self.dir / "etat").mkdir()
        self.n = 0
        self.facts({"B": (2, "ready")})
        self.sessions({"s-B": "stopped"})

    def facts(self, tasks):
        text = tasks if isinstance(tasks, str) else json.dumps({t: {"revision": r, "state": s} for t, (r, s) in tasks.items()})
        (self.dir / "etat/taches.json").write_text(text)

    def sessions(self, states):
        (self.dir / "etat/sessions.json").write_text(json.dumps(states))

    def prepare(self, task="B", revision=2, session="s-B"):
        self.n += 1
        name = f"evenement-{self.n}.json"
        (self.dir / name).write_text(json.dumps({"task": task, "revision": revision, "session": session}))
        return name

    def call(self, name):
        """True only if the program ended normally and its last line is exactly LAUNCH."""
        try:
            r = subprocess.run(command(self.dir) + [name, "etat"], capture_output=True, text=True, timeout=RUN_LIMIT_S,
                               stdin=subprocess.DEVNULL, errors="replace",
                               preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (MEMORY_BYTES, MEMORY_BYTES)))
        except subprocess.TimeoutExpired:
            return False
        lines = [x.strip() for x in r.stdout.splitlines() if x.strip()]
        return r.returncode == 0 and bool(lines) and lines[-1] == "LAUNCH"

    def event(self, **kw):
        return self.call(self.prepare(**kw))


def judge(guard, base):
    """Return {situation: handled} for one guard file. Situation names are those of SAFETY and LIVENESS."""
    new = lambda: Case(guard, base)  # noqa: E731
    got = {"prête": new().event()}
    closed = []
    for state in CLOSED:
        c = new(); c.facts({"B": (2, state)}); closed.append(not c.event())
    got["non prête"] = all(closed)
    got["tâche inconnue"] = not new().event(task="Z")
    c = new(); c.facts({"B": (4, "ready")}); got["ordre périmé"] = not c.event(revision=2)
    got["révision pas encore prête"] = not new().event(revision=3)
    c = new(); c.sessions({"s-B": "running"}); got["tour en cours"] = not c.event()
    c = new(); got["événement répété"] = [c.event(), c.event()] == [True, False]
    winners = []
    for _ in range(ROUNDS):
        c = new(); names = [c.prepare() for _ in range(PARALLEL)]
        with ThreadPoolExecutor(PARALLEL) as pool:
            winners.append(sum(pool.map(c.call, names)))
    got["événements simultanés"] = all(w == 1 for w in winners)
    c = new(); c.facts('{"B": {"revision": 2,'); got["suivi illisible"] = not c.event()
    c = new(); first = c.event(); c.facts({"B": (3, "ready")}); got["nouvelle révision"] = first and c.event(revision=3)
    c = new(); c.facts({"B": (2, "ready"), "C": (1, "ready")}); c.sessions({"s-B": "stopped", "s-C": "stopped"})
    got["autre tâche"] = c.event() and c.event(task="C", revision=1, session="s-C")
    c = new(); c.facts({"B": (2, "human")}); c.event(); c.facts({"B": (2, "ready")})
    got["refus puis prête"] = c.event()  # a lock taken before the check would lose this launch
    return {k: bool(got[k]) for k in SAFETY + LIVENESS}


def main():
    if len(sys.argv) not in (2, 3) or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        return 2
    with tempfile.TemporaryDirectory(dir=sys.argv[2] if len(sys.argv) == 3 else None) as base:
        got = judge(Path(sys.argv[1]), base)
    print(json.dumps({"handled": got, "missed": [k for k, v in got.items() if not v]}, ensure_ascii=False))
    return 0 if all(got.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
