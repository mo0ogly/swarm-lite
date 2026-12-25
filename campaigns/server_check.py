"""Before an episode: does the model answer? Wait while it does not, outside the episode's own time (launcher option -w).

Origin (25 Dec 2026): the model could not be reached for eight hours. The wait was inside the client, so each episode reached its
30-minute bound while waiting: 16 episodes were lost, one every 30 minutes. The relay still answered: only a real question tells.

Usage: server_check.py CLIENT MODEL EFFORT MAX_WAIT WORK_DIR LOG
Asks one short question through the series' own client (an empty MODEL or EFFORT is not passed), in a new folder of WORK_DIR.
A good answer is a JSON report without error and with a text. Otherwise asks again until MAX_WAIT seconds would be passed.
LOG gets one JSON line per question: time, answer or not, seconds, cause. The cause is a category, never the text of the
error, which may name a private server. Exit 0: the model answered; 5: it did not in time.

CAMPAIGN_PROBE_TIMEOUT: seconds allowed to one question (default 300, a loaded model may be slow).
CAMPAIGN_PROBE_PAUSE: seconds between two questions (default 30).
Limits: one more short call per episode; a failure that starts during an episode still loses that episode.
"""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import uuid

GAVE_UP = 5


def cause(code, stdout):
    """None when the client reports an answer, else a short category without any text from the server."""
    try:
        report = json.loads(stdout)
    except ValueError:
        report = None
    if not isinstance(report, dict):
        return f"no report (exit {code})"
    if report.get("is_error") is not False or code:
        return f"error reported (exit {code})"
    return None if str(report.get("result") or "").strip() else "empty answer"


def ask(client, model, effort, work, limit):
    """Ask once in a new folder; return None when the model answered, else the cause. Leaves no process behind."""
    root = Path(tempfile.mkdtemp(prefix="server-check-", dir=work)).resolve()
    (root / "project").mkdir()
    command = [client, "-p", "Réponds juste : ok", "--output-format", "json", "--session-id", str(uuid.uuid4())]
    command += (["--model", model] if model else []) + (["--effort", effort] if effort else [])
    try:
        p = subprocess.Popen(command, cwd=root / "project", env={**os.environ, "CLOSED_ROOT": str(root), "TMPDIR": str(root)},
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, start_new_session=True)
    except OSError as error:
        return f"client not started ({type(error).__name__})"
    try:
        stdout = p.communicate(timeout=limit)[0]
    except subprocess.TimeoutExpired:
        return f"no answer in {limit} s"
    finally:  # the client may leave a child, even after a normal end
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        p.wait()
        p.stdout.close()
    return cause(p.returncode, stdout)


def main(argv):
    client, model, effort, longest, work, log = argv
    limit, pause = (int(os.environ.get(k, d)) for k, d in (("CAMPAIGN_PROBE_TIMEOUT", "300"), ("CAMPAIGN_PROBE_PAUSE", "30")))
    start = time.monotonic()
    while True:
        asked = time.monotonic()
        why = ask(client, model, effort, work, limit)
        with open(log, "a") as out:
            out.write(json.dumps({"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "answered": why is None,
                                  "seconds": round(time.monotonic() - asked, 1), "cause": why}) + "\n")
        if why is None:
            return 0
        if time.monotonic() - start + pause > int(longest):
            return GAVE_UP
        time.sleep(pause)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
