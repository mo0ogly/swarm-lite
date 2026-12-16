"""Compare four matched local controller decisions; no workers or external effects."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from controlled_run import PLAN, ROOT, require


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit structured JSON")
    args = parser.parse_args()
    pairs = []
    with tempfile.TemporaryDirectory(prefix="swarm-lite-pairs-") as tmp:
        base = Path(tmp).resolve()
        plan = base / "plan.json"
        plan.write_text(json.dumps(PLAN), encoding="utf-8")

        def case(name, arm):
            def call(*cmd, code=0):
                p = subprocess.run(
                    [sys.executable, "-B", "-m", "swarm_lite.controller", "--db",
                     str(base / f"{name}-{arm}.sqlite3"), *cmd],
                    cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True,
                    encoding="utf-8", timeout=15, check=False,
                )
                require(p.returncode == code,
                        f"{name}/{arm}/{cmd[0]}: expected {code}, got {p.returncode}: {p.stderr.strip()}")
                if code == 0:
                    require(not p.stderr, "unexpected stderr on success")
                    return json.loads(p.stdout)
                require(bool(p.stderr.strip() or p.stdout.strip()), "unexplained refusal")
                return None

            def approve(task):
                call("approve", task, "--revision", "1", "--by", "demo-human")

            def state(task):
                row = next(r for r in call("status")["tasks"] if r["id"] == task)
                return {"state": row["state"], "reason": row["reason"]}

            call("init", str(plan))
            target = "b" if name == "dependency_receipt" else "a"
            if name != "approval" or arm:
                approve("a")
            if name == "dependency_receipt":
                approve("b")
                token = call("claim", "a", "--revision", "1")["token"]
                if arm:
                    call("complete", "a", "--revision", "1", "--token", token,
                         "--receipt", "synthetic:A")
            if name == "uncertain_prior_claim" and not arm:
                token = call("claim", "a", "--revision", "1")["token"]
                call("unknown", "a", "--revision", "1", "--token", token,
                     "--reason", "Synthetic receipt could not be established")
            rev = "2" if name == "requested_revision" and not arm else "1"
            before = state(target)
            response = call("claim", target, "--revision", rev, code=0 if arm else 2)
            after = state(target)
            if arm:
                require(isinstance(response.get("token"), str) and after["state"] == "claimed",
                        "successful claim lacks token or durable state")
            else:
                require(before == after, "a refused claim changed task state")
            return dict(task=target, requested_revision=int(rev), prior=before,
                        claim="allowed" if arm else "refused")

        for name in ("approval", "dependency_receipt", "uncertain_prior_claim", "requested_revision"):
            refused, allowed = case(name, False), case(name, True)
            expected = {"approval":"awaiting_approval", "dependency_receipt":"blocked",
                        "uncertain_prior_claim":"unknown", "requested_revision":"ready"}
            require(refused["prior"]["state"] == expected[name] and allowed["prior"]["state"] == "ready",
                    f"{name}: mismatched prior states")
            pairs.append({"changed_fact": name, "control": refused, "comparison": allowed})

    result = {"mode": "synthetic_local_only", "matched_pairs": pairs}
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Changed fact              Refused when                  Allowed when")
        for pair in pairs:
            a, b = pair["control"], pair["comparison"]
            left = f"{a['prior']['state']} (r{a['requested_revision']})"
            right = f"{b['prior']['state']} (r{b['requested_revision']})"
            print(f"{pair['changed_fact']:25} {left:29} {right}")
        print("Local claims only: no dispatch, external effect, or scientific replication.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ValueError, KeyError, StopIteration, subprocess.TimeoutExpired) as exc:
        print(f"Matched-case check failed: {exc}", file=sys.stderr)
        sys.exit(1)
