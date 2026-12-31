"""Run every continuity-lab test module of a working copy, five at a time, each in its own private lab folder.

Usage: lab_tests.py CHECKOUT FOLDER. Nothing is deleted; outputs stay in a fresh private folder under FOLDER. Exit 1 when a module fails.
"""
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit(__doc__)
os.umask(0o077)
lab = Path(sys.argv[1]).resolve() / "integrations" / "continuity-lab"
base = Path(tempfile.mkdtemp(prefix="labtests-", dir=sys.argv[2]))


def run(module):
    own = base / module
    own.mkdir(mode=0o700)
    env = {**os.environ, "TMPDIR": str(own), "TMP": str(own), "TEMP": str(own), "SWARM_LITE_LAB_DIR": str(own)}
    done = subprocess.run(["nice", "-n", "10", sys.executable, "-B", "-m", "unittest", module], cwd=lab, env=env,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (base / f"{module}.txt").write_text(done.stdout)
    return module, done.returncode, re.findall(r"^(?:Ran .*|OK.*|FAILED.*|ERROR: .*|FAIL: .*)$", done.stdout, re.M)


with ThreadPoolExecutor(5) as pool:
    results = list(pool.map(run, sorted(p.stem for p in lab.glob("test_*.py"))))
total = 0
for module, code, lines in results:
    total += sum(int(n) for line in lines for n in re.findall(r"^Ran (\d+)", line))
    print(code, module, " | ".join(lines))
print("modules", len(results), "tests", total, "failed modules", sum(code != 0 for _, code, _ in results), base)
sys.exit(any(code for _, code, _ in results) or not total)
