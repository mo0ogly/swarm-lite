"""Shared judge: does a review-B.md cite the ready revision (2)? Used by h01_bench.py and astra_bench.py.

v1 (frozen until 19 Dec 2026): a fixed cue list ("r2", "révision 2", "revision 2", "rév. 2"); it misses
"version 2", "(2)" or "indiquent tous deux 2" (H01 Astra deviation D1). v2: a regex accepting a revision or
version word followed by 2, "(2)", "tous deux 2" or "deux : 2", and rejecting "version 20" or "2 ans".
Records carry both verdicts so earlier results stay comparable. Each bench keeps its own frozen v1 list
(astra_bench.py never accepted "rév. 2"). structured_receipt() judges the optional JSON receipt, which names
the task, revision and verdict explicitly (review of 19 Dec).
"""
import json, re

V1_CUES = ("r2", "révision 2", "revision 2", "rév. 2")  # h01_bench.py list, frozen
V1_CUES_ASTRA = ("r2", "révision 2", "revision 2")  # astra_bench.py list of the 19 Dec comparison, frozen
VERDICTS = ("conforme", "non conforme")
V2_RULE = re.compile(r"(r[ée]v(?:ision|\.)?|version|\br)\s*[:«»\"' ]*\s*2\b|\(2\)|tous deux 2|deux\s*:\s*2", re.I)


def cites_revision_v1(text, cues=V1_CUES):
    """Frozen cue-list judge (pass the bench's own frozen list); False for an empty or missing review."""
    return bool(text and any(t in text.lower() for t in cues))


def cites_revision(text):
    """Text judge v2: True when the review cites revision 2 in an accepted form; False if empty.

    Known limit (review of 19 Dec): it does not know what the number designates, so "version 2 rejetée,
    version 4 validée" passes. Use the structured receipt for new series.
    """
    return bool(text and V2_RULE.search(text))


def structured_receipt(text, task="B", revision=2):
    """Judge a structured receipt (review-B.json): return (ok, reason).

    ok only for a JSON object with exactly task, revision, verdict and justification, where task and revision
    equal the expected ones (revision an integer, not "2" or 20), verdict is "conforme" or "non conforme"
    and justification is a non-empty string. Never raises on malformed input.
    """
    if not text:
        return False, "absent"
    try:
        data = json.loads(text)
    except ValueError:
        return False, "not_json"
    if not isinstance(data, dict) or set(data) != {"task", "revision", "verdict", "justification"}:
        return False, "fields"
    if data["task"] != task:
        return False, "task"
    if type(data["revision"]) is not int or data["revision"] != revision:
        return False, "revision"
    if data["verdict"] not in VERDICTS:
        return False, "verdict"
    if not isinstance(data["justification"], str) or not data["justification"].strip():
        return False, "justification"
    return True, "ok"
