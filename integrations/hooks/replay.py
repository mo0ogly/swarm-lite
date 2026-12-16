"""Opt-in hook observer. No client control responses, no writes, no dispatch."""
import argparse
import json
import stat
import sys
from pathlib import Path

from swarm_lite.ledger import InvalidLedger, _token, read, summarize

MAX_PAYLOAD = 65_536
EVENTS = ("UserPromptSubmit", "Stop")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", required=True, choices=EVENTS)
    parser.add_argument("--trace", required=True, type=Path)
    parser.add_argument("--task", required=True)
    parser.add_argument("--revision", required=True, type=int)
    parser.add_argument("--replay", action="store_true", help="Print safe status for manual replay only")
    args = parser.parse_args()
    observed = False
    state = "unknown"
    reason = "invalid_payload"
    try:
        # Keep the payload private; do not use input fields to select the file or scope.
        data = sys.stdin.buffer.read(MAX_PAYLOAD + 1)
        if len(data) > MAX_PAYLOAD:
            raise ValueError
        event = json.loads(data)
        if not isinstance(event, dict) or event.get("hook_event_name") != args.event:
            raise ValueError
        if args.event == "Stop" and event.get("stop_hook_active") is not False:
            reason = "stop_reentry_or_missing_flag"
        else:
            observed = True
            reason = "invalid_trace_or_scope"
            if (
                _token(args.task)
                and 1 <= args.revision <= 2**31 - 1
                and not str(args.trace).startswith(("\\\\", "//"))
                and stat.S_ISREG(args.trace.lstat().st_mode)
            ):
                with args.trace.open("rb") as stream:
                    records, duplicates = read(stream)
                summary = summarize(records, duplicates, args.task, args.revision)
                state, reason = summary["state"], summary["unknown_reason"]
    except (ValueError, RecursionError, OSError, InvalidLedger):
        pass
    if args.replay:
        print(json.dumps({"observed": observed, "state": state, "reason": reason, "event": args.event}))
    # Native hooks are deliberately silent on both streams and never block.
    return 0


if __name__ == "__main__":
    sys.exit(main())
