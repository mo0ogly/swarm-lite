"""Offline assay of historical RETEX assertions, not a replay of original runs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "integrations" / "continuity-lab"
# Each selector is exact. A missing test is an error, never a skipped success.
# The historical behaviour, product behaviour and choices of toy baselines differ.
CASES = {
    "H01": ("portable", "test_retex_gap_cli.RetexGapCLI.test_a_fresh_cli_observes_ready_but_does_not_dispatch"),
    "H02": ("linux_lab", "test_hook_timing.HookTiming.test_submit_with_and_without_native_id_then_competing_stop"),
    "H03": ("portable", "test_retex_regressions.RetexCounterexamples.test_completed_receipt_is_not_replayed_or_replaced"),
    "H04": ("portable", "test_retex_gap_cli.RetexGapCLI.test_no_late_completion_or_second_claim_after_unknown"),
    "H05": ("portable", "test_controller.TestController.test_explicit_approval_dependency_revision_and_receipt", "test_retex_regressions.RetexCounterexamples.test_revocation_removes_authority_for_unclaimed_task"),
    "H06": ("portable", "test_retex_regressions.RetexCounterexamples.test_upstream_receipt_does_not_imply_final_approval_or_effect"),
    "P01": ("portable", "test_controller.TestController.test_concurrent_claim_and_persistence"),
    "P02": ("portable", "test_controller.TestController.test_revocation_logged_and_refused_after_claim", "test_retex_regressions.RetexCounterexamples.test_uncertain_branch_does_not_block_independent_authorized_work"),
    "P03": ("portable_proxy", "test_controller.TestController.test_worker_envelope_and_structured_receipt", "test_retex_regressions.RetexCounterexamples.test_prepared_envelope_is_not_dispatch_or_receipt"),
    "D01": ("linux_lab_proxy", "test_reprise.Reprise.test_build_hold_with_ready_independent_review"),
    "D02": ("diagnostic_model_only",),
    "D03": ("portable_proxy", "test_retex_regressions.RetexCounterexamples.test_foreign_revision_receipt_does_not_close_claim", "test_cli.TestCli.test_filtering_revision"),
}
# Independently specified truth vectors, transformed into model inputs below.
# No row is derived from product output or presented as a tested product feature.
ORDER_FIXTURES = (
    (41, 45, True, True, "stop_excluded"),
    (45, 41, True, True, "causality_unknown"),
    (41, 45, False, True, "order_not_established"),
    (41, 45, True, False, "order_not_established"),
    (45, 45, True, True, "order_not_established"),
)


def chronology(receipt_seq, stop_seq, same_revision, common_sequence):
    if not same_revision or not common_sequence or receipt_seq == stop_seq:
        return "order_not_established"
    if receipt_seq < stop_seq:
        return "stop_excluded"
    return "causality_unknown"


def run_suite(path, selectors, env, cwd):
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "-q", *selectors],
        cwd=cwd,
        env={**env, "PYTHONPATH": str(ROOT) + os.pathsep + str(path)},
        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=100, check=False,
    )
    out = proc.stdout + proc.stderr
    count = re.search(r"^Ran (\d+) tests? in ", out, re.M)
    executed = int(count[1]) if count else 0
    ok = (proc.returncode == 0 and executed == len(selectors)
          and bool(re.search(r"^OK$", out, re.M)))
    return {
        "status": "pass" if ok else "fail",
        "exercised_checks": executed,
        "selectors": selectors,
        "unittest_exit": proc.returncode,
        "failure_category": None if ok else ("test_failed" if proc.returncode else "count_or_skip"),
    }


def current_git():
    try:
        p = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                           timeout=15, check=True)
        return p.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def source_sha(paths):
    data = {}
    for path in sorted(set(paths)):
        if path.is_file():
            data[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return data


def run_campaign(repeats, seed, scratch, require_linux):
    env = {"PATH": os.defpath, "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"}
    linux = sys.platform == "linux" and scratch.is_dir() and scratch.stat().st_dev != Path("/").stat().st_dev
    result = {"schema": 1, "mode": "offline_synthetic_only", "git_head": current_git(),
              "python": platform.python_version(), "system": platform.system(),
              "seed": seed, "repetitions": repeats, "linux_lab_available": linux, "rounds": []}
    tracked = [Path(__file__), ROOT / "examples/retex_campaign.py"]
    tracked.extend((ROOT / "swarm_lite").glob("*.py"))
    tracked.extend((ROOT / "tests").glob("*.py"))
    tracked.extend(LAB.glob("*.py"))
    result["source_sha256"] = source_sha(tracked)
    for rep in range(repeats):
        order = list(CASES)
        random.Random(seed + rep).shuffle(order)
        rows = {}
        with tempfile.TemporaryDirectory(prefix="historical-offline-") as raw:
            isolated = Path(raw).resolve()
            ee = {**env, "HOME": str(isolated)}
            for cid in order:
                scope, *selectors = CASES[cid]
                if scope == "diagnostic_model_only":
                    outcomes = [chronology(*f[:4]) for f in ORDER_FIXTURES]
                    truth = [f[4] for f in ORDER_FIXTURES]
                    # Proximity-only story: blames last Stop whenever a Stop is mentioned.
                    naive = ["stop_caused_delivery"] * len(truth)
                    r = {"status": "pass" if outcomes == truth else "fail",
                         "fixtures": [{"inputs": f[:4], "expected": f[4],
                                       "model": a, "proximity_only": n}
                                      for f, a, n in zip(ORDER_FIXTURES, outcomes, naive)],
                         "exercised_checks": len(truth)}
                elif scope.startswith("linux_lab"):
                    if not linux:
                        r = {"status": "not_run", "reason": "Linux separate scratch filesystem required",
                             "exercised_checks": 0}
                    else:
                        with tempfile.TemporaryDirectory(prefix="historical-lab-", dir=scratch) as root:
                            r = run_suite(LAB, selectors, {**ee, "TMPDIR": root, "SWARM_LITE_LAB_DIR": root}, LAB)
                else:
                    r = run_suite(ROOT / "tests", selectors, {**ee, "TMPDIR": str(isolated)}, ROOT)
                rows[cid] = {"scope": scope, **r}

            # Published paired experiment; baseline receives the same stale hint,
            # has no access to later ledger state, and performs no action.
            p = subprocess.run([sys.executable, "-B", "examples/retex_campaign.py", "--json"],
                               cwd=ROOT, env={**ee, "TMPDIR": str(isolated)}, stdin=subprocess.DEVNULL,
                               capture_output=True, text=True, timeout=120, check=False)
            paired = json.loads(p.stdout) if p.returncode == 0 else {"error": "paired_demo_failed", "exit": p.returncode}
            valid = paired.get("summary") == {"claimed": 1, "refused": 6, "agree": 3, "disagree": 4}
        result["rounds"].append({"round": rep + 1, "execution_order": order, "cases": rows,
                                 "paired_valid": valid, "paired_demo": paired})
    statuses = [r["status"] for rep in result["rounds"] for r in rep["cases"].values()]
    result["summary"] = {state: statuses.count(state) for state in ("pass", "fail", "not_run")}
    result["summary"]["paired_rounds_pass"] = sum(r["paired_valid"] for r in result["rounds"])
    ok = ("fail" not in statuses and (linux or not require_linux)
          and result["summary"]["paired_rounds_pass"] == repeats)
    return result, ok


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--seed", type=int, default=1721, help="shuffles case order only")
    parser.add_argument("--scratch", type=Path, default=Path("/dev/shm"))
    parser.add_argument("--require-linux-lab", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.repeats <= 20:
        parser.error("--repeats must be between 1 and 20")
    results, ok = run_campaign(args.repeats, args.seed, args.scratch.resolve(), args.require_linux_lab)
    print(json.dumps(results, indent=2, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
