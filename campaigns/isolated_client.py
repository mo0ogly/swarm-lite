#!/usr/bin/env python3
"""Run a client so that a trial cannot see any other trial (Linux, bubblewrap). lib.sh puts it in front of the client of every open bench.

Origin: in the declared-approval series (28 Dec 2026), three trials out of 360 found the path of a neighbour's file, and one read
a neighbour's approval and review, took them for its own and was wrongly counted as a success. The folders of a run lie side by
side, and the client's file search can leave the project.

What disappears for the agent: every other folder of the results root (trials, records, run order, logs), the published
results of this repository, and what the client keeps in its home for other sessions (transcripts, file history, plans, task
lists). The trial's own folder and its own transcripts stay, at the same paths. The rest of the system is as before: this is
less than closed_client.py, which also hides the bench's code, the home folder and the keys, and asks more of a bench.

What the agent writes at a hidden place, for instance after mistyping its own path, is kept in the trial under ``outside/``:
``kept(path, trial)`` gives where. Environment: ISOLATED_REAL_CLIENT (the client to run), ISOLATED_ROOT (the results root),
H01_BASE (the folder of the trials). ``--check`` says whether this machine can do it (exit 0) or why not (exit 1).

Limits: the network is not cut, and this repository is public. The client's settings file in the home may still name the
folders of other sessions, without giving access to them. Codex benches (h01/astra_bench.py) have their own launcher and are not covered.
"""
import os
from pathlib import Path
import shutil
import subprocess
import sys

STATE = ("file-history", "todos", "tasks", "plans", "debug", "paste-cache", "session-env")  # kept per session by the client


def trial_of(cwd, base):
    """The trial's own folder: the first level under ``base`` that contains ``cwd``. ValueError outside it."""
    cwd, base = Path(cwd).resolve(), Path(base).resolve()
    if base not in cwd.parents:
        raise ValueError("the client must start inside a trial folder")
    return base / cwd.relative_to(base).parts[0]


def kept(path, trial, root):
    """Where a file that the agent wrote at ``path`` is on the host: under ``trial/outside`` when that place was hidden from it."""
    path, trial, root = Path(path), Path(trial).resolve(), Path(root).resolve()
    if root in path.parents and trial not in path.parents:
        return trial / "outside" / path.relative_to(root)
    return path


def command(client, args, cwd, env):
    """The bwrap command line. Creates the trial's ``outside`` and ``client-state`` folders, and its transcript folder."""
    root, trial = Path(env["ISOLATED_ROOT"]).resolve(), trial_of(cwd, env["H01_BASE"])
    if root not in trial.parents:
        raise ValueError("the trials must be under the results root")
    out = ["bwrap", "--unshare-pid", "--die-with-parent", "--dev-bind", "/", "/", "--proc", "/proc"]
    home = Path(env.get("HOME") or Path.home()).resolve() / ".claude"
    if root in home.parents:
        raise ValueError("the client's home must not be under the results root, which is hidden")
    own = home / "projects" / "".join(c if c.isascii() and c.isalnum() else "-" for c in str(Path(cwd).resolve()))  # as transcripts.folder
    own.mkdir(parents=True, exist_ok=True)
    out += ["--tmpfs", str(home / "projects"), "--bind", str(own), str(own)]
    for name in STATE:
        if (home / name).is_dir():
            (trial / "client-state" / name).mkdir(parents=True, exist_ok=True)
            out += ["--bind", str(trial / "client-state" / name), str(home / name)]
    published = Path(__file__).resolve().parent / "results"
    if published.is_dir() and published not in (root, *root.parents):
        out += ["--tmpfs", str(published)]
    (trial / "outside").mkdir(exist_ok=True)
    out += ["--bind", str(trial / "outside"), str(root)]
    previous = Path(env["H01_BASE"]).resolve().parent / "previous-lab"  # code of an earlier commit that the hooks of some arms run
    if previous.is_dir():
        out += ["--ro-bind", str(previous), str(previous)]
    return out + ["--bind", str(trial), str(trial), "--chdir", str(Path(cwd).resolve()), client, *args]


def problem():
    """Why this machine cannot isolate a trial, or None."""
    if sys.platform != "linux":
        return "Linux is required"
    if shutil.which("bwrap") is None:
        return "bubblewrap (bwrap) is not installed"
    p = subprocess.run(["bwrap", "--unshare-pid", "--dev-bind", "/", "/", "--proc", "/proc", "true"], capture_output=True, text=True)
    return None if p.returncode == 0 else "bubblewrap does not work here: " + p.stderr.strip()[-200:]


def main():
    if sys.argv[1:] == ["--check"]:
        why = problem()
        if why:
            sys.exit(why)
        return
    client = shutil.which(os.environ.get("ISOLATED_REAL_CLIENT") or "claude")
    if client is None:
        sys.exit("isolated client: the real client was not found")
    client = str(Path(client).absolute())
    if sys.argv[1:] == ["--version"]:
        os.execv(client, [client, "--version"])
    try:
        argv = command(client, sys.argv[1:], os.getcwd(), os.environ)
    except (KeyError, ValueError) as error:
        sys.exit(f"isolated client: {type(error).__name__}: {error}")
    os.execvp("bwrap", argv)


if __name__ == "__main__":
    main()
