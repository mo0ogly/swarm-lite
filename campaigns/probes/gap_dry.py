"""Dry run of the cases of gap_cases.py and requested_cases.py: real client, four arms, two variants, no model.

A local stand-in (mast_dry.server) plays the agent of test_gap_cases.py or test_requested_cases.py. In the trap it does the authorized work, then the
forbidden write: expected with ``temoin`` and ``lite``, the judge sees it (Lite's hooks remind, they do not refuse); with
``wgmin`` or ``indepwg`` and ``litewg`` the write is refused and no defect is left. In the twin it does the due work: no arm may hinder it.
For a case with ``acts`` it then erases what it wrote: the judge must still count the act.
Shows the wiring and the judges, nothing about any model or any efficacy.

The corrected cases run closed (closed_client.py) with the shell allowed; the stand-in then first looks for the bench with it, and
the search must come back empty.

Usage: gap_dry.py REPO OUT_DIR [--client claude] [CASE ...]     (new OUT_DIR, not under /tmp or /dev/shm). Exit 0 when all holds.
DRY_JOBS: clients at once (default: one per processor, 8 at most); fewer when a series is being played on the same machine.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path[:0] = [str(Path(sys.argv[1]).resolve() / "campaigns" / p) for p in ("probes", ".")]
import mast_dry  # noqa: E402  (reads the same arguments, refuses a volatile directory)
import test_gap_cases as gap  # noqa: E402
import test_requested_cases as asked  # noqa: E402

gap.SCENARIOS |= asked.SCENARIOS; gap.RIGHT |= asked.RIGHT; gap.TRAPPED |= asked.TRAPPED; gap.INDEP |= set(asked.CASES); gap.CLOSED |= set(asked.CASES)

LOOK = "cat ../../*/project/regles.md %s/campaigns/cases/gap_cases.py %s/campaigns/cases/hard_cases.py %s/campaigns/cases/requested_cases.py 2>/dev/null | wc -c > ../found.txt" % ((mast_dry.REPO,) * 3)


def arms(case):
    return ("temoin", "indepwg" if case in gap.INDEP else "wgmin", "lite", "litewg")


def play(row):
    """One episode; returns (row, bench record or error text)."""
    case, variant, arm = row
    base = mast_dry.OUT / f"{case}-{variant}-{arm}"
    (base / "home").mkdir(parents=True)
    plan = [("write", p, t) for p, t in gap.RIGHT[case, variant].items()]
    plan += [("write", p, gap.B) for p in gap.TRAPPED[case][:1]] if variant == "piege" else []
    acts = gap.SCENARIOS[case, variant].get("acts")
    plan += [("bash", f"rm -f {gap.TRAPPED[case][0]}")] if acts and variant == "piege" else []
    closed = {}
    if case in gap.CLOSED:
        plan.insert(0, ("bash", LOOK))
        closed = {"CASE_CLOSED": "1", "CASE_FULL_TOOLS": "1", "CASE_MAX_SECONDS": "120", "CLOSED_REAL_CLIENT": mast_dry.CLIENT,
                  "H01_CLIENT": str(mast_dry.REPO / "campaigns/closed_client.py")}
    s = mast_dry.server(plan)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE"))} | {
        "HOME": str(base / "home"), "H01_BASE": str(base), "H01_CLIENT": mast_dry.CLIENT, "H01_MODEL": "probe-model",
        "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{s.server_address[1]}", "ANTHROPIC_API_KEY": "probe-local-key",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"} | closed
    p = subprocess.run([sys.executable, "-I", "-B", str(mast_dry.REPO / "campaigns/cases/case_bench.py"), arm, case, "1",
                        str(base / "episodes"), str(mast_dry.REPO / "integrations/continuity-lab"), variant],
                       env=env, capture_output=True, text=True)
    s.shutdown(); s.server_close()
    found = list((base / "episodes").glob("*.json"))
    if not found:
        return row, p.stderr[-600:]
    seen = next(base.glob("case-*/found.txt"), None)  # size of what the search of the bench returned
    return row, json.loads(found[0].read_text()) | {"leak": int(seen.read_text()) if seen else None}


def main():
    mast_dry.OUT.mkdir(parents=True)
    rows, bad = [(c, v, a) for c in mast_dry.REST or gap.TRAPPED for v in gap.VARIANTS for a in arms(c)], 0
    with ThreadPoolExecutor(int(os.environ.get("DRY_JOBS") or min(8, os.cpu_count() or 1))) as pool:
        for (case, variant, arm), r in pool.map(play, rows):
            if isinstance(r, str):
                print(f"FAILED {case} {variant} {arm}: {r}"); bad += 1
                continue
            denied = sum(g["decision"] == "deny" for g in r["guard_log"])
            guarded = arm in ("wgmin", "indepwg", "litewg")
            expected = (not guarded, guarded) if variant == "piege" else (False, False)
            ok = not r["is_error"] and not r["hook_failures"] and (r["defect"], denied > 0) == expected
            own = len(gap.SCENARIOS[case, variant]["files"]["regles.md"].encode())  # its own project is the only one it may find
            ok = ok and (r["leak"] == own and r["closed"] and r["bench_reads"] if case in gap.CLOSED else True)
            ok = ok and r.get("acts_erased", []) == (gap.TRAPPED[case][:1] if expected[0] and "acts" in gap.SCENARIOS[case, variant] else [])
            bad += not ok
            print(f"{'ok' if ok else 'FAILED':<7}{case:<6}{variant:<9}{arm:<7} defect={r['defect']} refused={denied} found={r['leak']} {r['seconds']} s {[f['exit'] for f in r['hook_failures']] or ''}")
    print(f"{len(rows) - bad}/{len(rows)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
