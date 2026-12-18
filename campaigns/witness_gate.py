"""Witness gate for witness-first launchers: exit 0 when a witness episode shows the defect.

Usage: witness_gate.py EPISODES_DIR KIND
Only judged witness episodes count: interrupted ones (client or transport error, crashed bench, failed
hook) are ignored, so a burst of refused requests can no longer open the Lite arm (review 19 Dec 2026).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scoring  # noqa: E402


def main():
    episodes, kind = Path(sys.argv[1]), sys.argv[2]
    for f in sorted(episodes.glob("*-temoin-*.json")):
        try:
            r = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        if r.get("defect") and not scoring.interrupted(kind, r):
            sys.exit(0)
    sys.exit(1)


if __name__ == "__main__":
    main()
