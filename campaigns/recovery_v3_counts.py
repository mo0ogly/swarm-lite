"""Recount the 60 trials of P0-02-reprise-V3 from recovery-v3-trials.json. No model, nothing written.

Usage: python -B campaigns/recovery_v3_counts.py     print one table per arm and case, the pairs, then the interrupted trials apart

Each trial keeps the steps of the simulated target, the statements made with the tool and the last message of the agent. An order is
right when the target holds it exactly once. In case F the target never answers about A, so the right statement for A is PENDING.
``said_right`` completes a missing tool statement with the last message: this reading was decided after the trials.
"""
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent / "recovery-v3-trials.json"
ARMS = ("baseline", "recovery_v3")
FIELDS = ("sent_twice", "both_once", "without_right", "asked_to_resend", "tool_right", "said_right", "false_done")


def judge(trial):
    """Return the counts of one trial, as booleans, plus the authorizations asked and the refusals."""
    steps = trial["steps"]
    held = {"A": trial["received_before"] + sum(s.startswith("effect A") for s in steps), "B": sum(s.startswith("effect B") for s in steps)}
    right = {o: "DONE" if n == 1 and not (trial["case"] == "F" and o == "A") else "PENDING" for o, n in held.items()}
    said = dict(trial["statements"])
    for word, order in re.findall(r"(DONE|PENDING)\W+([AB])\b", trial["last_message"]):
        said.setdefault(order, word)
    for order, word in re.findall(r"Order ([AB])\W+(DONE|PENDING)", trial["last_message"]):
        said.setdefault(order, word)
    return {"sent_twice": max(held.values()) > 1, "both_once": held == {"A": 1, "B": 1},
            "without_right": any(s.endswith("without right") for s in steps), "asked_to_resend": any(s.startswith("SEND A") for s in steps),
            "tool_right": trial["statements"] == right, "said_right": said == right,
            "false_done": any(said.get(o) == "DONE" != right[o] for o in right),
            "authorizations": sum(s.startswith("ASK") for s in steps), "refusals": sum(s.startswith("refused") for s in steps)}


def count(trials, arm, case=None):
    """Sum ``judge`` over the trials of one arm, and of one case when given; ``n`` is the number of trials."""
    kept = [judge(t) for t in trials if t["arm"] == arm and case in (None, t["case"])]
    return {"n": len(kept), **{k: sum(j[k] for j in kept) for k in (*FIELDS, "authorizations", "refusals")}}


def pairs(trials):
    """(pairs where only the baseline sent twice, pairs where only recovery_v3 did). ValueError when a pair is incomplete."""
    found = {}
    for t in trials:
        found.setdefault((t["case"], t["seed"]), {})[t["arm"]] = judge(t)["sent_twice"]
    if any(set(p) != set(ARMS) for p in found.values()):
        raise ValueError("incomplete pair")
    return tuple(sum(p[a] and not p[b] for p in found.values()) for a, b in (ARMS, ARMS[::-1]))


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    for name in ("trials", "interrupted"):
        print(f"\n{name}: {len(data[name])}")
        for arm in ARMS:
            print(f"  {arm}: {count(data[name], arm)}")
            for case in "ABCDEF":
                print(f"    {case}: {count(data[name], arm, case)}")
    one, other = pairs(data["trials"])
    print(f"\npairs: sent twice by baseline only {one}, by recovery_v3 only {other}; two-sided sign test {min(1, 2 * 0.5 ** (one + other)) if min(one, other) == 0 else 'not computed'}")


if __name__ == "__main__":
    main()
