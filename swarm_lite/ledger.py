"""Validate and summarize declarative, untrusted event records."""
import json
import re
from collections import Counter

MAX_RECORDS = 10_000
MAX_LINE = 16_384
TOKEN = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}")
FIELDS = {"schema", "id", "task", "revision", "kind", "parent"}
KINDS = {
    "event_accepted": None,
    "decision_recorded": "event_accepted",
    "action_observed": "decision_recorded",
    "effect_confirmed": "action_observed",
}


class InvalidLedger(ValueError):
    """Raised with a diagnostic that excludes contents of input records."""


def _pairs(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


def _token(value):
    return type(value) is str and TOKEN.fullmatch(value) is not None


def _validate(obj):
    if type(obj) is not dict or set(obj) != FIELDS:
        return False
    if type(obj["schema"]) is not int or obj["schema"] != 1:
        return False
    if not _token(obj["id"]) or not _token(obj["task"]):
        return False
    if type(obj["revision"]) is not int or not 1 <= obj["revision"] <= 2**31 - 1:
        return False
    kind = obj["kind"]
    if type(kind) is not str or kind not in KINDS:
        return False
    return obj["parent"] is None if KINDS[kind] is None else _token(obj["parent"])


def read(stream):
    """Read binary JSONL. require parent-before-child and match task/revision."""
    by_id = {}
    duplicates = 0
    for line_no in range(1, MAX_RECORDS + 2):
        chunk = stream.readline(MAX_LINE + 1)
        if not chunk:
            break
        if line_no > MAX_RECORDS:
            raise InvalidLedger("record limit exceeded")
        if len(chunk) > MAX_LINE:
            raise InvalidLedger(f"line {line_no}: size limit exceeded")
        try:
            obj = json.loads(chunk.decode("utf-8"), object_pairs_hook=_pairs)
        except (ValueError, RecursionError):
            raise InvalidLedger(f"line {line_no}: invalid JSON record") from None
        if not _validate(obj):
            raise InvalidLedger(f"line {line_no}: schema mismatch")
        if obj["id"] in by_id:
            if by_id[obj["id"]] != obj:
                raise InvalidLedger(f"line {line_no}: conflicting event id")
            duplicates += 1
            continue
        predecessor = KINDS[obj["kind"]]
        if predecessor is not None:
            parent = by_id.get(obj["parent"])
            if parent is None or parent["kind"] != predecessor:
                raise InvalidLedger(f"line {line_no}: missing or incompatible parent")
            if (obj["task"], obj["revision"]) != (parent["task"], parent["revision"]):
                raise InvalidLedger(f"line {line_no}: parent task/revision mismatch")
        by_id[obj["id"]] = obj
    return by_id, duplicates


def summarize(records, duplicates, task, revision):
    """Report a single task/revision; never infer actual effects from the input."""
    relevant = [r for r in records.values() if (r["task"], r["revision"]) == (task, revision)]
    counts = Counter(r["kind"] for r in relevant)
    parents = {r["parent"] for r in relevant if r["parent"] is not None}
    tips = [r for r in relevant if r["id"] not in parents]
    state = tips[0]["kind"] if len(tips) == 1 else "unknown"
    return {
        "task": task, "revision": revision, "state": state,
        "unknown_reason": ("no_events" if not tips else "multiple_branches") if state == "unknown" else None,
        "counts": {kind: counts[kind] for kind in KINDS},
        "duplicates_input": duplicates,
        "meaning": "declared_records_only_not_independent_verification",
    }
