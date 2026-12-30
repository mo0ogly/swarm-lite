#!/usr/bin/env python3
"""Start the queue of Swarm-Lite trial series again after a reboot. Guide: campaigns/SERIES-QUEUE.md.

    lite_queue.py status            what each series would do now; changes nothing
    lite_queue.py start             (the service) wait for the external disk, then start what is not finished
    lite_queue.py continue NAME     play the missing trials of a series cut in the middle (run by ``start`` as lite-NAME)
    lite_queue.py release NAME      a person has looked at a series that stopped by itself: let ``start`` take it again
    lite_queue.py pause | check | resume     pause between two trials, verify, go on (pause_queue.py)

State of a series, read in its own log and results:
    done      its log ends with END and no error
    active    its unit is running
    fresh     no result yet: its frozen launcher is started again as it was, and waits for the series before it
    cut       some results, no end: only the trials without a record are played, in the same order, in the same folders
    held      it stopped by itself, for a reason other than the shutdown. Nothing is started for it nor for the series after it (in its lane)
A file named ``hold`` beside this script keeps everything stopped. The series are listed in queue.json, in order.
Two series with a different ``lane`` in queue.json may run side by side. A series without a lane is alone: it waits for all those before it.

It never mounts a disk, never deletes a result, never changes a launcher, a protocol or a frozen copy. A trial in progress at
the cut starts again from zero. An unreadable record (power cut while writing) is set aside in ``episodes-cut/`` and played again.
"""
import datetime
import fcntl
import glob
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONF = json.loads((Path(os.environ.get("LITE_QUEUE_CONF") or HERE / "queue.json")).read_text())
SERIES = {s["name"]: s for s in CONF["series"]}
VOLUME, CHAIN, UNIT = CONF["volume"], Path(CONF["chain"]), CONF.get("unit_prefix", "lite-")
FREE = {"volume": 20, "main": 10} | CONF.get("min_free_gib", {})  # GiB kept free on the trials' disk and on the main one
LINE = re.compile(r"^(\S+) (END|STOP|START|RESUME|RESUMED|RELEASED|queue free)\b.*?(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)?\s*(?:commit.*)?$")


def say(tag, text):
    print(f"{tag} {text} {time.strftime('%F %T')}", flush=True)


def stop(tag, text):
    say(tag, f"STOP: {text}")
    sys.exit(1)


def volume_ready():
    """The expected disk, by identity, mounted read-write. Its folder alone proves nothing."""
    found = subprocess.run(["findmnt", "-no", "UUID,OPTIONS", VOLUME["path"]], capture_output=True, text=True).stdout.split()
    return len(found) == 2 and found[0] == VOLUME["uuid"] and "rw" in found[1].split(",") and os.access(CHAIN, os.W_OK)


def active(name):
    return subprocess.run(["systemctl", "--user", "is-active", "-q", UNIT + name]).returncode == 0


def last_shutdown():
    """(end of the previous boot, start of this one) as timestamps, or None."""
    rows = subprocess.run(["journalctl", "-q", "--list-boots", "-o", "json"], capture_output=True, text=True).stdout
    try:
        boots = {b["index"]: b for b in json.loads(rows)}
        return boots[-1]["last_entry"] / 1e6, boots[0]["first_entry"] / 1e6
    except (ValueError, KeyError, TypeError):
        return None


def state(s, shutdown=None):
    """One of done, active, fresh, cut, held; and why."""
    if active(s["name"]):
        freezer = subprocess.run(["systemctl", "--user", "show", UNIT + s["name"], "-p", "FreezerState", "--value"], capture_output=True, text=True)
        return "active", "PAUSED" if freezer.stdout.strip() == "frozen" else "unit running"
    log = CHAIN / f"{s['name']}.log"
    lines = log.read_text(errors="replace").splitlines() if log.exists() else []
    last = next((l for l in reversed(lines) if l.startswith(s["tag"] + " ") and LINE.match(l)), "")
    started = any(Path(o).exists() for o in s["outputs"])
    if last.startswith(f"{s['tag']} END") and not re.search(r"\b(?:rc|analysis)=[1-9]", last):
        return "done", last
    if re.match(rf"{s['tag']} (?:END|STOP)\b", last):
        when = re.findall(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d", last)
        at = datetime.datetime.strptime(when[-1], "%Y-%m-%d %H:%M:%S").timestamp() if when else 0
        if not (shutdown and shutdown[0] - 180 <= at <= shutdown[1]):  # programs killed by the shutdown also say STOP
            return "held", last
    return ("cut" if started else "fresh"), last or "no log yet"


def waits_for(name):
    """The series listed before this one that must not run beside it: all of them, except those of another lane."""
    lane, names = SERIES[name].get("lane"), list(SERIES)
    return [n for n in names[:names.index(name)] if not lane or SERIES[n].get("lane") in (None, lane)]


def start():
    """Start every unfinished series, in order, each in its own unit. Once at a time."""
    lock = open(HERE / "lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    waited = 0
    while not volume_ready():
        if waited % 3600 == 0:
            say("QUEUE", "the external disk is absent or not writable: waiting, nothing is started")
        time.sleep(30)
        waited += 30
    if (HERE / "hold").exists():
        say("QUEUE", "held by the file 'hold': nothing is started")
        return
    shutdown, held = last_shutdown(), set()
    for s in SERIES.values():
        if (HERE / "hold").exists():
            say("QUEUE", "paused meanwhile: nothing more is started")
            return
        if held & set(waits_for(s["name"])):
            continue
        what, why = state(s, shutdown)
        say("QUEUE", f"{s['name']}: {what} ({why})")
        if what == "held":
            say("QUEUE", f"{s['name']} stopped by itself: a person must look at it. The series after it are not started")
            held.add(s["name"])
            continue
        if what in ("done", "active"):
            continue
        if what == "fresh" or s.get("self_resuming"):
            command = ["/usr/bin/bash", str(CHAIN / s["launcher"]), s["commit"]]
        else:
            command = ["/usr/bin/python3", "-IB", str(Path(__file__).resolve()), "continue", s["name"]]
        log = CHAIN / f"{s['name']}.log"
        subprocess.run(["systemd-run", "--user", f"--unit={UNIT}{s['name']}", "--collect", "-p", f"StandardOutput=append:{log}",
                        "-p", f"StandardError=append:{log}", *command], check=True)


def plan(step):
    """The rows series.sh writes for this step: (replicate, model, effort, campaign, seed). Same rule, checked against its plan.tsv."""
    rows = []
    for r in range(1, step["replicates"] + 1):
        cells = [(m, c) for m in step["models"].split() for c in step["campaigns"].split()]
        random.Random(step["seed"] + r).shuffle(cells)
        for m, c in cells:
            name, _, effort = m.partition(":")
            seed = int(hashlib.sha256(f"{step['seed']}|{r}|{name}|{effort}|{c}".encode()).hexdigest()[:8], 16)
            rows.append((str(r), name, effort or "-", c, str(seed)))
    return rows


def series_folder(step):
    """The folder of this step's series, or None when it never started."""
    text = "replicate\tmodel\teffort\tcampaign\tseed\n" + "".join("\t".join(row) + "\n" for row in plan(step))
    found = [p.parent for p in Path(step["out"]).glob("series-*/plan.tsv") if p.read_text() == text]
    if len(found) > 1:
        raise RuntimeError(f"{len(found)} series folders for one step")
    return found[0] if found else None


def manifests(step, series_id):
    for path in glob.glob(f"{step['out']}/*/*/manifest.json"):
        man = json.loads(Path(path).read_text())  # an unreadable manifest raises: a person must look
        if man.get("series_id") == series_id:
            yield Path(path).parent, man


def play(s, step, env, tag):
    """Finish one step. Return True when all its runs ended without error."""
    tree, folder = s["tree"], series_folder(step)
    env = env | step["env"]
    if folder is None:
        command = ["bash", "campaigns/run/series.sh", "-M", step["models"], "-C", step["campaigns"], "-n", str(step["loops"]), "-R", str(step["replicates"]),
                   "-S", str(step["seed"]), "-w", "43200", "-P", s["protocol"], "-c", s["client"], "-o", step["out"]]
        return subprocess.run(command, cwd=tree, env=env, stdin=subprocess.DEVNULL).returncode == 0
    log = folder / "series.log"
    text = log.read_text() if log.exists() else ""
    if "ALL DONE" in text:
        return "ALL DONE" in text and ", 0 campaign run(s) failed" in text
    if "STOPPED" in text or "FAILED r" in text:
        stop(tag, f"{folder.name} had stopped or failed before the cut")
    env["SERIES_ID"] = folder.name
    with open(log, "a") as out:
        def run(command, **more):
            return subprocess.run(command, cwd=tree, env=env | more, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT).returncode
        print(f"RESUMED after a reboot {time.strftime('%F %T')}", file=out, flush=True)
        for r, model, effort, camp, seed in plan(step):
            campaign, _, arms = camp.partition("=")
            mine = [(d, m) for d, m in manifests(step, folder.name) if str(m.get("order_seed")) == seed and m["model_requested"] == model and m["campaign"] == campaign]
            if len(mine) > 1:
                stop(tag, f"{len(mine)} folders for one run")
            if mine and (mine[0][0] / "resultats.md").exists():
                continue
            print(f"=== r{r} {model} {camp} seed={seed} {time.strftime('%H:%MZ', time.gmtime())}" + (" (continued)" if mine else ""), file=out, flush=True)
            if mine:
                code = run(["bash", str(HERE / "continue-run.sh"), str(mine[0][0])], **{k: str(v) for k, v in (mine[0][1].get("bench_env") or {}).items()})
            else:
                command = ["bash", f"campaigns/run/{campaign}.sh", "-n", str(step["loops"]), "-m", model, "-c", s["client"], "-o", step["out"], "-s", seed]
                code = run(command + (["-e", effort] if effort != "-" else []) + (["-a", arms.replace(",", " ")] if arms else []) + ["-w", "43200"])
            if code:
                print(f"{'STOPPED' if code == 5 else 'FAILED'} r{r} {model} {camp}", file=out, flush=True)
                return False
            print(f"done r{r} {model} {camp}", file=out, flush=True)
        print(f"ALL DONE {time.strftime('%H:%MZ', time.gmtime())}, 0 campaign run(s) failed", file=out, flush=True)
    return True


def records(s):
    return sum(len(glob.glob(f"{o}/*/*/episodes/*.json")) for o in s["outputs"])


def resume(name):
    """Play what is missing in a cut series, then its analysis. The checks of the original launcher come first."""
    os.umask(0o077)
    s, tag = SERIES[name], SERIES[name]["tag"]
    git = lambda *a: subprocess.run(["git", "-C", s["tree"], *a], capture_output=True, text=True).stdout.strip()
    free = lambda p: os.statvfs(p).f_bavail * os.statvfs(p).f_frsize / 2**30
    if not volume_ready():
        stop(tag, "volume")
    if free(VOLUME["path"]) < FREE["volume"] or free("/") < FREE["main"]:
        stop(tag, "disk")
    if git("rev-parse", "HEAD") != s["commit"] or git("status", "--porcelain"):
        stop(tag, "tree")
    if hashlib.sha256(Path(CONF["client"]["path"]).read_bytes()).hexdigest() != CONF["client"]["sha256"]:
        stop(tag, "client")
    while any(active(n) for n in waits_for(name)):
        time.sleep(30)
    say(tag, f"RESUMED {records(s)}/{s['total']} kept")
    tmp = str(CHAIN / "tmp")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDECODE", "CLAUDE_CODE_"))} | {"TMPDIR": tmp, "TMP": tmp, "TEMP": tmp} | s["env"]
    for step in s["steps"]:
        if not play(s, step, env, tag):
            stop(tag, f"seed {step['seed']}: a run failed or the model did not answer")
    command, target = s["analysis"], Path(s["analysis_out"])
    with open(target, "w") as out:
        code = subprocess.run(["python3", "-IB", *command], cwd=s["tree"], stdout=out, stdin=subprocess.DEVNULL).returncode
    say(tag, f"END rc=0 analysis={code} episodes={records(s)}/{s['total']}")


def main(argv):
    if argv == ["status"]:
        shutdown = last_shutdown()
        print("volume", "ready" if volume_ready() else "ABSENT", "| hold", (HERE / "hold").exists())
        for s in SERIES.values():
            print(s["name"], *state(s, shutdown), f"| {records(s)}/{s['total']}")
    elif argv == ["start"]:
        start()
    elif len(argv) == 2 and argv[1] in SERIES and argv[0] == "continue":
        resume(argv[1])
    elif len(argv) == 2 and argv[1] in SERIES and argv[0] == "release":
        with open(CHAIN / f"{argv[1]}.log", "a") as log:
            print(f"{SERIES[argv[1]]['tag']} RELEASED {time.strftime('%F %T')}", file=log)
    elif argv in (["pause"], ["check"], ["resume"]):
        sys.path.insert(0, str(HERE))  # -I omits it
        import pause_queue
        try:
            sys.exit(0 if getattr(pause_queue, argv[0])() in (None, True) else 1)
        except KeyboardInterrupt:
            sys.exit(130)
        except (RuntimeError, OSError, ValueError, KeyError) as error:
            sys.exit(f"REFUSED {error}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
