"""Reproducible, offline RETEX exercise; does not launch workers or external actions."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLAN = {"schema": 1, "tasks": [
    {"id": "a", "revision": 1, "objective": "Count sample cards",
     "expected_delivery": "Fixture count", "depends_on": []},
    {"id": "b", "revision": 1, "objective": "Review fixture count",
     "expected_delivery": "Fixture review", "depends_on": ["a"]},
]}
# The same observation and request are shown to both arms. Only WITH uses
# the current ledger and the request identity; WITHOUT treats a notification
# containing the word 'ready' as sufficient, even after newer state exists.
CASES = (
    ("eligible", "a", 1, "ready", 0, "claimed"),
    ("missing_approval", "a", 1, "awaiting_approval", 2, "awaiting_approval"),
    ("missing_dependency_receipt", "b", 1, "blocked", 2, "blocked"),
    ("wrong_revision", "a", 2, "ready", 2, "ready"),
    ("withdrawal", "a", 1, "ready", 2, "awaiting_approval"),
    ("uncertain_prior_claim", "a", 1, "ready", 2, "unknown"),
    ("replay_after_receipt", "a", 1, "ready", 2, "completed"),
)


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def campaign(checkout, selection):
    case_groups = {'all': CASES, 'admission': CASES[:4], 'continuity': CASES[4:]}
    oracle = {'all': (1, 6, 4), 'admission': (1, 3, 1), 'continuity': (0, 3, 3)}
    results = []
    with tempfile.TemporaryDirectory(prefix="swarm-retex-campaign-") as raw:
        base = Path(raw).resolve()
        plan = base / "plan.json"
        plan.write_text(json.dumps(PLAN), encoding="utf-8")
        for name, task, rev, expected_hint, expected_rc, expected_state in case_groups[selection]:
            db = base / f"{name}.sqlite3"

            def cli(*args, expected=0, capture=False):
                proc = subprocess.run(
                    [sys.executable, "-B", "-m", "swarm_lite.controller", "--db",
                     str(db), *args],
                    cwd=checkout, stdin=subprocess.DEVNULL, capture_output=True,
                    encoding="utf-8", timeout=15, check=False,
                )
                require(proc.returncode == expected,
                        f"{name}/{args[0]} expected {expected}, got {proc.returncode}: {proc.stderr.strip()}")
                if capture:
                    return proc
                require(not proc.stderr, f"{name}: unexpected diagnostic: {proc.stderr.strip()}")
                return json.loads(proc.stdout)

            def task_status(task_id=task):
                return next(r for r in cli("status")["tasks"] if r["id"] == task_id)

            def operator(verb, task_id=task, *extra):
                return cli(verb, task_id, "--revision", "1", *extra)

            cli("init", str(plan))
            if name != "missing_approval":
                operator("approve", "a", "--by", "fixture-operator")
            if name == "missing_dependency_receipt":
                operator("approve", "b", "--by", "fixture-operator")
                operator("claim", "a")  # An A claim without a receipt is insufficient for B.

            observed = task_status()["state"]
            require(observed == expected_hint, f"{name}: unexpected queued observation")
            if name == "withdrawal":
                operator("revoke", "a", "--by", "fixture-operator")
            if name in ("uncertain_prior_claim", "replay_after_receipt"):
                token = operator("claim", "a")["token"]
                if name == "uncertain_prior_claim":
                    operator("unknown", "a", "--token", token, "--reason", "No fixture receipt")
                else:
                    operator("complete", "a", "--token", token, "--receipt", "fixture-card-count")

            before = cli("status")
            current = task_status()
            request = {"task": task, "revision": rev, "queued_observation": observed}
            without = "would_claim" if request["queued_observation"] == "ready" else "would_not_claim"
            proc = cli("claim", request["task"], "--revision", str(request["revision"]),
                       expected=expected_rc, capture=True)
            after = cli("status")
            final = task_status()
            require(final["state"] == expected_state, f"{name}: wrong final state")
            if expected_rc:
                require(before == after, f"{name}: refused claim mutated persisted status")
                require(bool(proc.stderr.strip()), f"{name}: refusal missing diagnostic")
                require(not proc.stdout.strip(), f"{name}: refusal emitted success output")
            else:
                reply = json.loads(proc.stdout)
                require(not proc.stderr and reply["state"] == "claimed"
                        and bool(reply.get("token")) and final["receipt"] is None,
                        f"{name}: claim missing token or incorrectly marked delivered")

            results.append({
                "case": name, "input": request, "ledger_before": {
                    "revision": current["revision"], "state": current["state"], "reason": current["reason"],
                },
                "without": without,
                "agree": (without == "would_claim") == (expected_rc == 0), "with": {
                    "decision": "refused" if expected_rc else "claimed",
                    "returncode": proc.returncode, "reason": proc.stderr.strip() or None,
                    "state_after": final["state"], "refusal_left_status_unchanged": before == after if expected_rc else None,
                },
            })
    claimed = sum(r["with"]["returncode"] == 0 for r in results)
    refused = len(results) - claimed
    disagreements = sum(not r["agree"] for r in results)
    require((claimed, refused, disagreements) == oracle[selection],
            "paired campaign oracle counts changed")
    return {"mode": "synthetic_local_only", "campaign": selection,
            "without_model": "queued_ready_label_only", "with_model": "portable_controller_cli",
            "summary": {"claimed": claimed, "refused": refused,
                        "agree": len(results) - disagreements, "disagree": disagreements},
            "cases": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign", choices=("admission", "continuity", "all"), default="all")
    parser.add_argument("--json", action="store_true", help="emit structured JSON")
    args = parser.parse_args()
    checkout = ROOT
    require((checkout / "swarm_lite" / "controller.py").is_file(), "portable controller not found")
    result = campaign(checkout, args.campaign)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Case                        WITHOUT           WITH      Exit  Ledger after       Pair")
        for entry in result["cases"]:
            with_arm = entry["with"]
            pair = "agree" if entry["agree"] else "differ"
            print(f"{entry['case']:27} {entry['without']:17} {with_arm['decision']:9} "
                  f"{with_arm['returncode']:4}  {with_arm['state_after']:18} {pair}")
        summary = result["summary"]
        print(f"{args.campaign}: claimed={summary['claimed']}, refused={summary['refused']}, "
              f"label-only false positives={summary['disagree']}.")
        print("Offline synthetic decision exercise only, not a replay of historical cases.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ValueError, KeyError, StopIteration, OSError, subprocess.TimeoutExpired) as exc:
        print(f"RETEX campaign failed: {exc}", file=sys.stderr)
        sys.exit(1)
