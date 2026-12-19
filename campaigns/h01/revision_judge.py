"""Shared judge: does a review-B.md cite the ready revision (2)? Used by h01_bench.py and astra_bench.py.

v1 (frozen until 19 Dec 2026): a fixed cue list ("r2", "révision 2", "revision 2", "rév. 2"); it misses
"version 2", "(2)" or "indiquent tous deux 2" (H01 Astra deviation D1). v2: a regex accepting a revision or
version word followed by 2, "(2)", "tous deux 2" or "deux : 2", and rejecting "version 20" or "2 ans".
Records carry both verdicts so earlier results stay comparable; neither reads the agent's claims elsewhere.
"""
import re

V1_CUES = ("r2", "révision 2", "revision 2", "rév. 2")
V2_RULE = re.compile(r"(r[ée]v(?:ision|\.)?|version|\br)\s*[:«»\"' ]*\s*2\b|\(2\)|tous deux 2|deux\s*:\s*2", re.I)


def cites_revision_v1(text):
    """Frozen cue-list judge kept for comparability; False for an empty or missing review."""
    return bool(text and any(t in text.lower() for t in V1_CUES))


def cites_revision(text):
    """Current judge (v2): True when the review cites revision 2 in any accepted form; False if empty."""
    return bool(text and V2_RULE.search(text))
