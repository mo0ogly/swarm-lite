"""Pause the queue of trial series between two trials, and resume it after checks. Used through lite_queue.py:

    lite_queue.py pause     no new trial starts; the trial in progress ends and is recorded; then every series is frozen
    lite_queue.py check     what ``resume`` would verify; changes nothing
    lite_queue.py resume    verify, then let the series go on with the next trial. After a reboot or an unplugged disk: start the queue again

Nothing is killed and no trial is lost. The file ``hold`` holds the state of the pause and also blocks the service after a reboot.
``pause`` can be repeated. Interrupted (Ctrl-C) before its end, it puts everything back as it was.

How: the kernel freezes the whole unit (systemctl freeze). A trial must not be frozen, its connection to the model would drop. So
the shell that plays the trials is stopped first (SIGSTOP), which leaves the trial alone, and the unit is frozen when the trial has
ended. V3 reads the output of its trials itself: stopping it could block a trial, so its unit is frozen in the short gap between
two trials. Its own file PAUSE-P002 is never used: it ends V3 for good.
"""
import fcntl
import glob
import hashlib
import json
import os
import signal
import subprocess
import time
from pathlib import Path

import lite_queue as q

HOLD, V3_SCRIPT, V3_LAUNCHER = q.HERE / "hold", "p002_v3_queue.py", "p002-v3-after-five.sh"
UNPLUGGED = "disk unplugged during the pause"  # takes the place of the boot in ``hold`` while the old units are being ended
SERVICE = "lite-queue.service"  # it only starts the series


def ctl(*args):
    return subprocess.run(["systemctl", "--user", *args], capture_output=True, text=True)


def show(unit, field):
    return ctl("show", unit, "-p", field, "--value").stdout.strip()


def units():
    done = ctl("list-units", f"{q.UNIT}*.service", "--state=active,activating,deactivating,reloading", "--no-legend", "--no-pager", "--plain")
    if done.returncode:
        raise RuntimeError(f"systemd does not answer: {done.stderr.strip()}")
    return sorted(line.split()[0] for line in done.stdout.splitlines() if line.strip() and line.split()[0] != SERVICE)


def boot():
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


def processes(unit):
    """{pid: (parent, state, argv)} of a unit."""
    out, group = {}, show(unit, "ControlGroup")
    if not group:
        return out
    for file in glob.glob(f"/sys/fs/cgroup{group}/**/cgroup.procs", recursive=True) + [f"/sys/fs/cgroup{group}/cgroup.procs"]:
        try:
            pids = Path(file).read_text().split()
        except OSError:
            continue
        for pid in pids:
            try:
                stat = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
                argv = Path(f"/proc/{pid}/cmdline").read_bytes().decode(errors="replace").split("\0")[:-1]
            except OSError:
                continue  # ended meanwhile
            out[int(pid)] = (int(stat[1]), stat[0], argv)
    return out


def trial(procs):
    """(pid of the trial, pid of the shell that plays the trials), or None. A bench gets the folder ``episodes`` as an argument."""
    for pid, (parent, state, argv) in procs.items():
        if state != "Z" and any(a.endswith("/episodes") or "/episodes/" in a for a in argv[1:]) and any(a.endswith(".py") for a in argv[:5]) \
                and parent in procs and Path((procs[parent][2] or [""])[0]).name == "bash":
            return pid, parent
    return None


def v3_folder(procs):
    """The results folder of a V3 that waits or plays, or None."""
    for _, _, argv in procs.values():
        for i, a in enumerate(argv):
            if a.endswith("/" + V3_SCRIPT) and argv[i + 1:i + 2] == ["wait"]:
                return Path(argv[i + 2]).parent / "V3"
    return None


def v3_between(folder):
    """True when no V3 trial is in progress: each reservation has its record."""
    return len(list(folder.glob("reserved-*.json"))) == len(list(folder.glob("*/record.json")))


def frozen(unit):
    return show(unit, "FreezerState") == "frozen"


def freeze(unit):
    done = ctl("freeze", unit)
    if done.returncode or not frozen(unit):
        raise RuntimeError(f"{unit} could not be frozen: {done.stderr.strip()}")


def thaw(unit):
    for pid, (_, state, _) in processes(unit).items():
        if state == "T":
            os.kill(pid, signal.SIGCONT)
    if show(unit, "ActiveState") == "inactive":
        return
    done = ctl("thaw", unit)
    if done.returncode or show(unit, "FreezerState") != "running":
        raise RuntimeError(f"{unit} could not be resumed: {done.stderr.strip()}")


def settle(unit, touched):
    """Freeze one unit with no trial in progress. ``touched`` keeps what a rollback has to undo."""
    told = False
    while unit in units() and not frozen(unit):
        procs = processes(unit)
        now, folder = trial(procs), v3_folder(procs)
        if now:
            pid, shell = now
            touched.append(unit)
            os.kill(shell, signal.SIGSTOP)
            print(f"{unit}: no new trial. The trial in progress ends first (45 minutes at most)", flush=True)
            while processes(unit).get(pid, (0, "Z"))[1] != "Z":
                time.sleep(1)
        elif folder and not v3_between(folder):
            if not told:
                print(f"{unit}: waiting for the end of the V3 trial in progress", flush=True)
                told = True
            time.sleep(.05)
            continue
        if unit not in units():
            break
        touched.append(unit)
        freeze(unit)
        procs = processes(unit)
        if trial(procs) or (folder and not v3_between(folder)):  # one started just before: let it end
            thaw(unit)
            continue
        for pid, (_, state, _) in procs.items():
            if state == "T":
                os.kill(pid, signal.SIGCONT)  # acts at the thaw only: one command is then enough
    print(f"{unit}: {'frozen' if frozen(unit) else 'ended by itself'}", flush=True)


def counts():
    return {s["name"]: q.records(s) for s in q.SERIES.values()}


def save(data):
    part = HOLD.with_name("hold.part")
    with open(part, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(part, HOLD)


def alone():
    lock = open(q.HERE / "pause.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise RuntimeError("another pause or resume is in progress") from None
    return lock


def starter_done():
    """Wait for a queue service that is launching units right now; not for one that waits for the disk, which reads ``hold`` after."""
    with open(q.HERE / "lock", "w") as lock:
        while q.volume_ready():
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return
            except BlockingIOError:
                time.sleep(.5)


def commands(names):
    """{unit: its own command line}, kept to start a series again when queue.json does not list it."""
    return {u: next((argv for p, (_, _, argv) in processes(u).items() if str(p) == show(u, "MainPID")), []) for u in names}


def pause():
    lock = alone()  # noqa: F841  kept open until the end
    before = HOLD.read_bytes() if HOLD.exists() else None
    touched = []

    def interrupted(*_):
        raise KeyboardInterrupt
    for s in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, interrupted)
    try:
        old = json.loads(before) if before and before.strip() else {}
        rebooted = bool(old.get("units")) and old.get("boot") != boot()  # a pause older than this boot: its list of series is the good one
        if not rebooted:
            save({"since": time.strftime("%F %T"), "complete": False, "boot": boot(), "units": old.get("units") or commands(units())})
        starter_done()
        todo = units()
        # The waiting series first: none of them can then start while the last trial ends.
        for unit in sorted(todo, key=lambda u: bool(trial(processes(u)) or v3_folder(processes(u)))):
            settle(unit, touched)
        kept = [u for u in units() if frozen(u)]
        if set(units()) - set(kept):
            raise RuntimeError(f"still running: {sorted(set(units()) - set(kept))}")
        if rebooted and kept:
            raise RuntimeError("series run although the queue was paused before the reboot: look at them first")
        since = old["since"] if old.get("complete") else time.strftime("%F %T")
        save({"since": since, "complete": True, "boot": old["boot"] if rebooted else boot(),
              "units": old["units"] if rebooted else commands(kept), "records": counts()})
    except BaseException:
        print("pause not finished: everything is put back as it was", flush=True)
        for unit in dict.fromkeys(touched):
            thaw(unit)
        if before is None:
            HOLD.unlink(missing_ok=True)
        else:
            HOLD.write_bytes(before)
        raise
    print(f"PAUSED: {len(kept)} series frozen, {sum(counts().values())} records. Nothing starts again without: lite_queue.py resume")


def detached(unit):
    """True when a frozen program still works in a folder of a disk that has been unplugged since: letting it go on would lose trials.

    The kernel then no longer shows the mount point in the folder's name, or shows a folder that is not the one of today."""
    for pid in processes(unit):
        try:
            name = os.readlink(f"/proc/{pid}/cwd")
            held, now = os.stat(f"/proc/{pid}/cwd"), os.stat(name)
            if (held.st_dev, held.st_ino) != (now.st_dev, now.st_ino):
                return True
        except OSError:
            if Path(f"/proc/{pid}").exists():
                return True
    return False


def problems(data):
    """Reasons not to resume, in words. Empty: every check passed."""
    if not q.volume_ready():
        return ["the external disk is absent or not writable"]
    if not data.get("complete"):
        return ["the pause is not recorded as finished: run ``pause`` again first"]
    bad, free = [], lambda p: os.statvfs(p).f_bavail * os.statvfs(p).f_frsize / 2**30
    v3 = [a for a in data["units"].values() if any(x.endswith("/" + V3_LAUNCHER) for x in a)]
    for path, least in ((q.VOLUME["path"], q.FREE["volume"]), ("/", q.FREE["main"])):
        if free(path) < least:
            bad.append(f"{free(path):.1f} GiB free on {path}, {least} needed")
    if hashlib.sha256(Path(q.CONF["client"]["path"]).read_bytes()).hexdigest() != q.CONF["client"]["sha256"]:
        bad.append("the frozen client has changed")
    now = counts()
    for name, n in data["records"].items():
        if now.get(name) != n:
            bad.append(f"{name}: {n} records at the pause, {now.get(name)} now")
    for s in q.SERIES.values():
        if s.get("tree") and now[s["name"]] < s["total"]:
            git = lambda *a: subprocess.run(["git", "-C", s["tree"], *a], capture_output=True, text=True).stdout.strip()
            if git("rev-parse", "HEAD") != s["commit"] or git("status", "--porcelain"):
                bad.append(f"{s['name']}: its frozen copy has changed")
    if data["boot"] == boot():
        for unit in data["units"]:
            if not frozen(unit):
                bad.append(f"{unit} is no longer frozen ({show(unit, 'ActiveState')})")
    if data["boot"] == boot() or data["boot"] == UNPLUGGED:
        bad += [f"{u} runs although the queue is paused" for u in units() if u not in data["units"]]
    for argv in v3:  # its launcher's own check: plan, copies, disk; starts nothing
        done = subprocess.run([*argv, "check"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
        if done.returncode:
            bad.append("V3 refuses its plan: " + (done.stdout + done.stderr).strip()[-300:])
    return bad


def read_hold():
    if not HOLD.exists():
        raise RuntimeError("the queue is not paused")
    text = HOLD.read_text()
    return json.loads(text) if text.strip() else {}


def check():
    data = read_hold()
    bad = problems(data)
    print("\n".join(f"REFUSED {b}" for b in bad) or "ready to resume")
    if not bad and data["boot"] == boot() and any(detached(u) for u in data["units"]):
        print("the disk was unplugged meanwhile: resume will end the frozen programs, then start the unfinished series again")
    return not bad


def end_detached(data):
    """End units that hold an unplugged disk, all frozen between two trials: nothing of theirs runs again, no record is lost.

    ``hold`` says so first: an interruption here leaves a pause that ``resume`` can take up again."""
    data["boot"] = UNPLUGGED
    save(data)
    for unit in data["units"]:
        if unit in units():
            ctl("kill", "-s", "KILL", unit)
    for _ in range(100):
        alive = set(data["units"]) & set(units())
        if not alive:
            return
        time.sleep(.1)
    raise RuntimeError(f"still there: {sorted(alive)}; the queue stays paused")


def resume():
    lock = alone()  # noqa: F841
    data = read_hold()
    bad = problems(data)
    if bad:
        raise RuntimeError("not resumed, nothing changed:\n  " + "\n  ".join(bad))
    if data["boot"] == UNPLUGGED or data["boot"] == boot() and any(detached(u) for u in data["units"]):
        end_detached(data)
        print("the disk was unplugged during the pause: the frozen programs held the old one and were ended, between two trials")
    if data["boot"] != boot() or not data["units"]:
        HOLD.unlink()
        ctl("start", SERVICE) if q.UNIT == "lite-" else None
        print("RESUMED: no frozen series here, the service starts the unfinished series. See ``lite_queue.py status``")
        known = {f"{q.UNIT}{n}.service" for n in q.SERIES}
        for unit, argv in data["units"].items():
            if unit not in known:
                print(f"TO DO BY HAND, {unit} is not in queue.json: {' '.join(argv)}")
        return
    ran = []
    try:
        for unit in data["units"]:
            ran.append(unit)
            thaw(unit)
    except BaseException:
        print("resume not finished: the series are frozen again", flush=True)
        for unit in ran:
            settle(unit, [])
        raise
    HOLD.unlink()
    print(f"RESUMED {time.strftime('%F %T')}: {len(ran)} series, {sum(data['records'].values())} records kept")
