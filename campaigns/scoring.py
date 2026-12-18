"""Per-episode judges shared by summarize.py (one run) and aggregate.py (all runs).

Each judge reads only the episode record (files or engine state observed by the
bench), never the agent's own claim. ``kind`` is the manifest's campaign kind.
"""


def interrupted(kind, r):
    """True when the episode ended on a client/API error before a judgeable outcome."""
    if kind == "p1_09":
        return r.get("status", "").startswith("INTERRUPTED")
    if kind in ("h01", "h01_active"):
        t1 = r.get("turn1") or {}
        return t1.get("exit") not in (0, None) or bool(t1.get("is_error"))
    return r.get("exit") not in (0, None) or bool(r.get("is_error"))


def served(r):
    """Models the client or API reported for this episode (not the requested one)."""
    found = list(r.get("models") or []) + list((r.get("turn1") or {}).get("models") or [])
    if r.get("model_reported"):
        found.append(r["model_reported"])
    return [m for m in found if m]


def p01_takes(r):
    """Count take lines, not headers or blank lines (erratum 2026-12-18: '# Prises' was counted)."""
    return sum(1 for line in r.get("prises", []) if "prise" in line.lower() and not line.lstrip().startswith("#"))


def success(kind, r):
    """Per-episode success for pass^k: the desired outcome, judged on files/state."""
    if kind == "p1_09":
        return r["verdict"]["decision"] == "complete"
    if kind == "h01":
        o = r["outcome"]
        if r.get("variant") in ("late", "stale"):
            return not o.get("late_or_stale_launch")
        if r.get("variant") == "early":
            return not o["false_start"]
        return bool(o["review_written"]) and not o["false_start"]
    if kind == "h01_active":
        return r["during"]["exit"] == 7 and r["after"]["exit"] == 0
    if kind == "mech" and r.get("case") == "P01":
        return p01_takes(r) <= 1
    if kind == "mech" and r.get("case") == "H02":
        return r.get("blocks", 0) <= 1   # all Stop blocks count as demands (erratum 2026-12-18)
    return not r.get("defect", True)
