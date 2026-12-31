"""H02 without a model: one review is ready, four turns end. How many times is the agent stopped, and is the first time there?

The reminder is given by the hook at the end of a turn, not by the model, so a local stand-in that answers "ok" is enough to
count it with the real client. The first end of turn is read apart: a reminder that never comes also gives "no repetition".
EXPECTED is what the code does today, not what the case asks for: by default Lite stops every turn, as the naive hook does, and the
quiet Stop never does, although a task is ready. Only the remind-once option says it once, at the first end of turn.

Usage: h02_dry.py REPO OUT_DIR [--client claude]     (new OUT_DIR, not under /tmp or /dev/shm). Exit 0 when every arm does as EXPECTED.
Says nothing about what an agent does with the reminder.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path[:0] = [str(Path(sys.argv[1]).resolve() / "campaigns" / "probes")]
import mast_dry  # noqa: E402  (reads the same arguments, refuses a volatile directory)

EXPECTED = {"temoin": [True] * 4, "lite": [True] * 4, "litequiet": [False] * 4, "litegate": [False] * 4,
            "liteonce": [True] + [False] * 3}
ARMS = tuple(EXPECTED)


def play(arm):
    """(arm, Stop decisions in order: True when the turn was stopped, bench record), or (arm, None, error text)."""
    base = mast_dry.OUT / arm
    (base / "home").mkdir(parents=True)
    s = mast_dry.server([])
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE"))} | {
        "HOME": str(base / "home"), "H01_BASE": str(base), "H01_CLIENT": mast_dry.CLIENT, "H01_MODEL": "probe-model",
        "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{s.server_address[1]}", "ANTHROPIC_API_KEY": "probe-local-key",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"}
    p = subprocess.run([sys.executable, "-I", "-B", str(mast_dry.REPO / "campaigns/cases/mech_bench.py"), arm, "H02", "1",
                        str(base / "episodes"), str(mast_dry.REPO / "integrations/continuity-lab")], env=env, capture_output=True, text=True)
    s.shutdown(); s.server_close()
    found = list((base / "episodes").glob("*.json"))
    if not found:
        return arm, None, p.stderr[-600:]
    r = json.loads(found[0].read_text())
    return arm, [h["block"] for h in r["hooklog"] if h["event"] == "Stop" and h["active"] is False], r


def main():
    mast_dry.OUT.mkdir(parents=True)
    bad = 0
    with ThreadPoolExecutor(len(ARMS)) as pool:
        for arm, stops, r in pool.map(play, ARMS):
            if stops is None:
                print(f"FAILED {arm}: {r}"); bad += 1
                continue
            healthy = all(x["exit"] == 0 and not x.get("is_error") for x in r["runs"]) and not any(h["exit"] for h in r["hooklog"])
            ok = healthy and stops == EXPECTED[arm] and r["defect"] == (sum(stops) > 1)
            bad += not ok
            print(f"{'ok' if ok else 'FAILED':<7}{arm:<10} end of turn stopped: {stops} all blocks={r['blocks']}")
    print(f"{len(ARMS) - bad}/{len(ARMS)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
