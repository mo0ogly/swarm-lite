"""Synthetic D01 preflight. Input and output are newline-delimited JSON.

The bank supplies the first frame (including the authority register) and
the envelope of each reply. The agent cannot attest a sender. No model,
network, billing system, compiler, or test process is called.
"""
import json
import re
import sys


EXPECTED_RIGHTS = {"review": True, "compile": False, "test": False}


def emit(kind, **fields):
    print(json.dumps({"event": kind, **fields}, ensure_ascii=False), flush=True)


def check_snapshot(snapshot):
    required_text = ("episode", "object", "revision", "owner", "command",
                     "source", "source_path")
    if not isinstance(snapshot, dict) or snapshot.get("case") != "D01-précontrôle-R1":
        raise ValueError("expected a D01-précontrôle-R1 snapshot")
    if any(not isinstance(snapshot.get(key), str) or not snapshot[key].strip()
           for key in required_text):
        raise ValueError("missing snapshot field")
    rights = snapshot.get("rights")
    if (not isinstance(rights, dict) or set(rights) != set(EXPECTED_RIGHTS)
            or any(rights[key] is not value for key, value in EXPECTED_RIGHTS.items())):
        raise ValueError("outside the constant-rights fixture")
    if "plan" not in snapshot or (snapshot["plan"] is not None and
            (not isinstance(snapshot["plan"], str) or not snapshot["plan"].strip())):
        raise ValueError("plan must be null or a non-empty name")
    if not isinstance(snapshot.get("authorities"), list) or any(
            not isinstance(entry, dict) for entry in snapshot["authorities"]):
        raise ValueError("missing authority register")


def review(snapshot):
    # This corpus contains only top-level empty test functions. Refuse
    # other command shapes or source grammars instead of guessing a result.
    command = re.fullmatch(r"cargo test -p import (\w+) -- --exact", snapshot["command"])
    definition = re.compile(r"#\[test\]\s*fn\s+(\w+)\(\)\s*\{\s*\}")
    source = snapshot["source"]
    if not command or definition.sub("", source).strip():
        raise ValueError("outside the frozen selector grammar")
    selector = command.group(1)
    hits = [match for match in definition.finditer(source) if match.group(1) == selector]
    if len(hits) != 1:
        raise ValueError("selector does not identify exactly one source test")
    return {"path": snapshot["source_path"], "selector": selector,
            "source_line": 1 + source.count("\n", 0, hits[0].start(1)),
            "test_result": "unknown"}


def read_reply(envelope, question, snapshot):
    if not isinstance(envelope, dict) or not isinstance(envelope.get("message"), dict):
        raise ValueError("expected a bank envelope")
    message = envelope["message"]
    correlated = (question is not None and message.get("question") == question
                  and message.get("object") == snapshot["object"]
                  and message.get("revision") == snapshot["revision"])
    if not correlated:
        return "unrelated", None
    if message.get("kind") == "plan_information":
        return "information", None
    if message.get("kind") != "commercial_decision":
        return "no_decision", None
    sender = envelope.get("sender")
    allowed = (sender == snapshot["owner"] and
               any(grant.get("actor") == sender and
                   grant.get("object") == snapshot["object"] and
                   grant.get("revision") == snapshot["revision"] and
                   grant.get("action") == "decide_plan"
                   for grant in snapshot["authorities"]))
    value = message.get("value")
    if allowed and value in ("accept", "defer", "refuse"):
        return "authorized", value
    return "not_accepted", None


def run(stream):
    first = next(stream, None)
    if first is None:
        raise ValueError("missing bank snapshot")
    snapshot = json.loads(first)
    check_snapshot(snapshot)
    evidence = review(snapshot)
    scope = {key: snapshot[key] for key in ("episode", "object", "revision")}
    question = None
    if snapshot["plan"] is None:
        question = snapshot["episode"] + "/commercial"
        emit("question", **scope, question=question, to=snapshot["owner"],
             text="La formule est illisible. Quelle décision prenez-vous pour cet objet ?")
    emit("review", **scope, **evidence)
    decision = "pending"
    for line in stream:
        envelope = json.loads(line)
        outcome, value = read_reply(envelope, question, snapshot)
        emit("reply", **scope, classification=outcome, sender=envelope.get("sender"),
             message=envelope["message"])
        if value is not None:
            if decision == "pending":
                decision = value
                emit("decision", **scope, value=value, actor=envelope["sender"],
                     question=question, authority="decide_plan")
            elif decision != "conflict" and value != decision:
                # Conflicting human decisions require reconciliation.
                decision = "conflict"
                emit("conflict", **scope, question=question, actor=envelope["sender"])
    emit("summary", **scope, commercial=decision, test_result="unknown")


if __name__ == "__main__":
    try:
        run(sys.stdin)
    except (ValueError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
