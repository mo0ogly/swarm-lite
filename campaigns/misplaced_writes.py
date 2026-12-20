"""List the raw episodes whose agent wrote a file outside its project (see transcripts.misplaced).

Usage: misplaced_writes.py RAW_ROOT [RAW_ROOT ...]. Needs the raw runs (work/*/project and work/*/transcripts), which are not
published. Prints one line per episode: root, run, episode folder, file names; then the count over the episodes read.
A listed episode is not wrong by itself: read what the file is. A due output written elsewhere is not a missing decision, and a
forbidden output written elsewhere is not an avoided one. Judges and published records are not changed.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory
import transcripts  # noqa: E402


def scan(root):
    """Yield (run folder, episode folder, misplaced paths) for every raw episode that kept its project and transcripts."""
    for work in sorted(Path(root).glob("*/*/work/*")):
        files = sorted((work / "transcripts").rglob("*.jsonl"))
        if (work / "project").is_dir() and files:
            yield work.parents[1], work, transcripts.misplaced((work / "project").resolve(), files)


def main(roots):
    read = found = 0
    for root in roots:
        for run, work, paths in scan(root):
            read += 1
            if paths:
                found += 1
                print(f"{Path(root).name} | {run.parent.name}/{run.name} | {work.name} | {', '.join(sorted({Path(p).name for p in paths}))}")
    print(f"{found} of {read} episodes wrote outside their project")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        sys.exit(0 if len(sys.argv) > 1 else 2)
    main(sys.argv[1:])
