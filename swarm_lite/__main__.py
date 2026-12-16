"""CLI: python -m swarm_lite {validate,summarize} INPUT."""
import argparse
import json
import sys
from pathlib import Path
import stat

from .ledger import InvalidLedger, _token, read, summarize


def main():
    parser = argparse.ArgumentParser(description="Diagnose declarative local JSONL; no actions are launched.")
    cli = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "summarize"):
        sub = cli.add_parser(name)
        sub.add_argument("input", help="Path to a local regular file, or - for stdin.")
        if name == "summarize":
            sub.add_argument("--task", required=True)
            sub.add_argument("--revision", required=True, type=int)
    args = parser.parse_args()
    if args.command == "summarize" and (not _token(args.task) or not 1 <= args.revision <= 2**31 - 1):
        parser.error("invalid task identifier or revision")
    try:
        if args.input == "-":
            records, duplicates = read(sys.stdin.buffer)
        else:
            path = Path(args.input)
            if args.input.startswith(("\\\\", "//")) or not stat.S_ISREG(path.lstat().st_mode):
                raise InvalidLedger("expected a regular file, not a symlink or network share")
            with path.open("rb") as stream:
                records, duplicates = read(stream)
        out = {"valid": True, "unique_events": len(records), "duplicates_input": duplicates}
        if args.command == "summarize":
            out = summarize(records, duplicates, args.task, args.revision)
    except OSError:
        print("input unavailable", file=sys.stderr)
        return 2
    except InvalidLedger as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(out, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
