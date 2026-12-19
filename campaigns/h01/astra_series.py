"""Run the pre-registered H01 Astra comparison (protocols/astra-20261219.md) in a seeded random order.

Usage: astra_series.py OUT_DIR [--seed N] [--episodes N] [--arms "ARM ..."] [--dry-run]
Cells: none×nominal, guard×{nominal,early,stale}, lite×{nominal,early,stale}; N episodes each (default 10).
Writes OUT_DIR/plan.tsv (order, arm, variant, episode) before the first episode, then runs astra_bench.py
sequentially (one Codex client at a time), waiting while MemAvailable < 1 GiB. A bench failure is logged and
the series continues; missing records are reported by astra_analyze.py, never imputed. Requires ASTRA_BASE
and LITE_LAB_CODE like astra_bench.py; refuses a dirty checkout so the commit recorded is the code run.
"""
import argparse, random, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CELLS = [("none", "nominal")] + [(a, v) for a in ("guard", "lite") for v in ("nominal", "early", "stale")]


def plan(seed, episodes, cells=None):
    """Return the seeded, interleaved episode order as (arm, variant, episode) tuples (default: CELLS)."""
    order = [(a, v, str(i)) for a, v in (cells or CELLS) for i in range(1, episodes + 1)]
    random.Random(seed).shuffle(order)
    return order


def mem_available_kib():
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1])
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=20261219)
    ap.add_argument("--episodes", type=int, default=10)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--arms", help="space-separated arms, each × nominal/early/stale (amendment D2: guardrev)")
    a = ap.parse_args()
    out = Path(a.out)
    cells = [(arm, v) for arm in a.arms.split() for v in ("nominal", "early", "stale")] if a.arms else None
    order = plan(a.seed, a.episodes, cells)
    if a.dry_run:
        print("\n".join("\t".join(o) for o in order))
        return 0
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=HERE, capture_output=True, text=True)
    if dirty.returncode or dirty.stdout.strip():
        sys.exit("refused: checkout dirty or not a git tree; commit first so the recorded commit is the code run")
    out.mkdir(parents=True, exist_ok=False)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    (out / "series.txt").write_text(f"commit {commit}\nseed {a.seed}\nepisodes {a.episodes}\n")
    (out / "plan.tsv").write_text("order\tarm\tvariant\tepisode\n" + "".join(
        f"{i}\t{arm}\t{v}\t{ep}\n" for i, (arm, v, ep) in enumerate(order, 1)))
    for i, (arm, v, ep) in enumerate(order, 1):
        while mem_available_kib() < 1048576:
            time.sleep(30)
        print(f"=== {i}/{len(order)} {arm} {v} {ep} {time.strftime('%H:%M:%SZ', time.gmtime())}", flush=True)
        r = subprocess.run([sys.executable, str(HERE / "astra_bench.py"), arm, v, ep, str(out / "records")])
        if r.returncode:
            print(f"FAILED {arm} {v} {ep} exit={r.returncode} (series continues)", flush=True)
    print("SERIES DONE", time.strftime("%H:%MZ", time.gmtime()), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
