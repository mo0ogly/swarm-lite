"""Run an offline two-task orchestration demonstration with synthetic evidence."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLAN = {
    "schema": 1,
    "tasks": [
        {"id": "a", "revision": 1, "objective": "Prepare a sample card",
         "expected_delivery": "Fixture card count recorded", "depends_on": []},
        {"id": "b", "revision": 1, "objective": "Check the sample card count",
         "expected_delivery": "Fixture count checked", "depends_on": ["a"]},
    ],
}


def require(condition, description):
    if not condition:
        raise RuntimeError(description)


def main():
    if len(sys.argv) != 1:
        print("Usage: python -B examples/controlled_run.py", file=sys.stderr)
        return 2
    checks = []

    with tempfile.TemporaryDirectory(prefix="swarm-lite-demo-") as tmp:
        directory = Path(tmp).resolve()
        plan = directory / "demo-plan.json"
        plan.write_text(json.dumps(PLAN), encoding="utf-8")

        def client(name):
            db = directory / name

            def call(*args, expected=0, capture=False):
                proc = subprocess.run(
                    [sys.executable, "-B", "-m", "swarm_lite.controller", "--db",
                     str(db), *args],
                    cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True,
                    encoding="utf-8", timeout=15, check=False,
                )
                if capture:
                    return proc
                return outcome(proc, expected, args[0])
            return call

        def outcome(proc, expected, verb):
            require(proc.returncode == expected,
                    f"{verb}: expected exit {expected}, got {proc.returncode}: {proc.stderr.strip()}")
            if expected != 0:
                require(bool(proc.stderr.strip() or proc.stdout.strip()), f"{verb}: no refusal diagnostic")
                return None
            require(not proc.stderr, f"{verb}: unexpected stderr")
            result = json.loads(proc.stdout)
            require(isinstance(result, dict), f"{verb}: expected JSON object")
            return result

        def status(call, task):
            value = next(x for x in call("status")["tasks"] if x["id"] == task)
            require(value["revision"] == 1, f"{task}: wrong revision")
            require(isinstance(value["state"], str) and value["state"], f"{task}: missing state")
            return value["state"], value.get("reason")

        def check(name, observed=None):
            data = {"check": name}
            if observed is not None:
                data["observed"] = observed
            checks.append(data)

        happy = client("happy.sqlite3")
        happy("init", str(plan))
        before = status(happy, "a")
        happy("claim", "a", "--revision", "1", expected=2)
        require(status(happy, "a") == before == ("awaiting_approval", "approval_required"),
                "approval refusal not explained or changed state")
        check("approval_required", {"state": before[0], "reason": before[1]})
        happy("approve", "a", "--revision", "1", "--by", "demo-human")
        happy("approve", "b", "--revision", "1", "--by", "demo-human")

        blocked = status(happy, "b")
        happy("claim", "b", "--revision", "1", expected=2)
        require(status(happy, "b") == blocked == ("blocked", "dependencies_incomplete"),
                "dependency refusal not explained or changed state")
        check("dependency_required", {"state": blocked[0], "reason": blocked[1]})

        happy("claim", "a", "--revision", "2", expected=2)
        check("wrong_revision_refused")

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(happy, "claim", "a", "--revision", "1", capture=True) for _ in range(2)]
            results = [job.result() for job in jobs]
        require(sorted(x.returncode for x in results) == [0, 2], "expected one winning claim and one refusal")
        for proc in results:
            if proc.returncode == 0:
                winning_token = outcome(proc, 0, "claim")["token"]
            else:
                outcome(proc, 2, "claim")
        require(isinstance(winning_token, str) and bool(winning_token), "missing winning claim token")
        check("claim_once", {"successes": 1, "refusals": 1})

        claimed = status(happy, "a")
        happy("complete", "a", "--revision", "1", "--token", "incorrect-demo-token",
              "--receipt", "synthetic:A", expected=2)
        require(status(happy, "a") == claimed == ("claimed", "receipt_not_recorded_no_retry"),
                "wrong token changed task state")
        happy("claim", "b", "--revision", "1", expected=2)
        check("claim_is_not_completion")

        # No worker process: these two local, deterministic operations are the
        # only work performed after the respective claims in this demo.
        fixture_card = json.dumps({"cards": ["red", "blue", "yellow"]}, sort_keys=True)
        a_receipt = "synthetic:A:" + hashlib.sha256(fixture_card.encode("utf-8")).hexdigest()
        happy("complete", "a", "--revision", "1", "--token", winning_token, "--receipt", a_receipt)
        changed = status(happy, "b")
        require(changed == ("ready", "approved_dependencies_complete"),
                "recorded receipt did not make dependent task ready")
        b_token = happy("claim", "b", "--revision", "1")["token"]
        count = len(json.loads(fixture_card)["cards"])
        require(count == 3, "the demo's synthetic acceptance check failed")
        b_receipt = f"synthetic:B:checked_cards={count}"
        happy("complete", "b", "--revision", "1", "--token", b_token, "--receipt", b_receipt)
        stored_receipts = {row["id"]: row["receipt"] for row in happy("status")["tasks"]}
        require(stored_receipts == {"a": a_receipt, "b": b_receipt}, "recorded receipts differ from submitted evidence")
        final = {task: status(happy, task) for task in ("a", "b")}
        require(all(v == ("completed", "operator_receipt") for v in final.values()),
                "successful chain did not converge to recorded operator receipts")
        check("receipt_unlocks_dependent_task",
              {"terminal_states": final, "checked_cards": count, "recorded_receipts_match": True})

        uncertain = client("uncertain.sqlite3")
        uncertain("init", str(plan))
        for task in ("a", "b"):
            uncertain("approve", task, "--revision", "1", "--by", "demo-human")
        token = uncertain("claim", "a", "--revision", "1")["token"]
        old_a = status(uncertain, "a")
        uncertainty = "Synthetic receipt could not be established"
        uncertain("unknown", "a", "--revision", "1", "--token", token, "--reason", uncertainty)
        a_row = next(x for x in uncertain("status")["tasks"] if x["id"] == "a")
        require(a_row["uncertainty"] == uncertainty and a_row["receipt"] is None,
                "uncertain state lost its diagnosis or fabricated a receipt")
        uncertain_a, uncertain_b = status(uncertain, "a"), status(uncertain, "b")
        require(old_a[0] == "claimed" and uncertain_a == ("unknown", "operator_marked_unknown")
                and uncertain_b == ("blocked", "dependencies_incomplete"),
                "unknown state or next action not explained")
        uncertain("claim", "a", "--revision", "1", expected=2)
        uncertain("claim", "b", "--revision", "1", expected=2)
        require(status(uncertain, "a") == uncertain_a and status(uncertain, "b") == uncertain_b,
                "retry changed unknown or dependent state")
        check("unknown_requires_reconciliation_no_retry",
              {"a": {"state": uncertain_a[0], "reason": uncertain_a[1]},
               "b": {"state": uncertain_b[0], "reason": uncertain_b[1]}})

    print(json.dumps({"mode": "synthetic_local_only", "checks": checks}, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ValueError, KeyError, StopIteration, subprocess.TimeoutExpired) as exc:
        print(f"Controlled-run check failed: {exc}", file=sys.stderr)
        sys.exit(1)
