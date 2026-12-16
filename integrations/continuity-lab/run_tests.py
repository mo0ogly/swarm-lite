"""Run the Linux continuity tests in a private directory on a separate filesystem."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch", default="/dev/shm",
                        help="trusted local filesystem distinct from / (default: /dev/shm)")
    args = parser.parse_args()
    if sys.platform != "linux":
        parser.error("this bench requires Linux")
    os.umask(0o077)
    try:
        scratch = Path(args.scratch).resolve(strict=True)
        if not scratch.is_dir() or scratch.stat().st_dev == Path("/").stat().st_dev:
            parser.error("--scratch must be a local directory on a filesystem distinct from /")
        with tempfile.TemporaryDirectory(prefix="swarm-lite-lab-", dir=scratch) as root:
            result = subprocess.run(
                [sys.executable, "-B", "-m", "unittest", "discover", "-s", ".", "-v"],
                cwd=Path(__file__).resolve().parent,
                env={**os.environ, "TMPDIR": root, "SWARM_LITE_LAB_DIR": root},
                check=False,
            )
    except OSError:
        parser.exit(2, "cannot create or run the isolated continuity test directory\n")
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
