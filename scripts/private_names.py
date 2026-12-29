"""Refuse private names in the lines added by the staged diff. Usage: PUBLISH_MASK_TERMS="name1,name2" private_names.py

The names are never written in this public file. Home and removable-disk paths are refused too. Exit 1: found; 2: no list given.
"""
import os
import re
import subprocess
import sys

terms = [t.strip() for t in os.environ.get("PUBLISH_MASK_TERMS", "").split(",") if t.strip()]
if not terms:
    sys.exit(print("set PUBLISH_MASK_TERMS (comma-separated)", file=sys.stderr) or 2)
diff = subprocess.run(["git", "diff", "--cached", "--unified=0"], capture_output=True, check=True).stdout.decode(errors="replace")
added = "\n".join(x for x in diff.splitlines() if x.startswith("+") and not x.startswith("+++"))
found = sorted({m.group(0) for p in [*map(re.escape, terms), r"/home/(?!someone\b)\w+", r"/run/media/(?!someone\b)\w+"] for m in re.finditer(p, added, re.I)})
print("private names:", found)
sys.exit(bool(found))
