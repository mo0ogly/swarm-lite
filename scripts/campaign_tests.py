#!/usr/bin/env python3
"""Run one part of the campaign tests: campaign_tests.py PART PARTS, for example 1 3.

The files campaigns/test_*.py are taken in alphabetical order and dealt in turn, so every file belongs to exactly one part and a new file
needs no list to update. Parts are meant for separate checkouts: some tests empty a shared scratch folder, so two parts must not run in the
same one. Exit 1 when a test fails or when a file holds no test; 2 on bad usage.
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "campaigns"


def files(part, parts):
    """The test files of one part, numbered from 1."""
    return sorted(p.name for p in HERE.glob("test_*.py"))[part - 1::parts]


def main(argv):
    if len(argv) != 2 or not all(a.isdigit() for a in argv) or not 1 <= int(argv[0]) <= int(argv[1]):
        print("usage: campaign_tests.py PART PARTS", file=sys.stderr)
        return 2
    names = files(*map(int, argv))
    suite, empty = unittest.TestSuite(), []
    for name in names:
        found = unittest.TestLoader().discover(str(HERE), pattern=name)
        if not found.countTestCases():
            empty.append(name)
        suite.addTests(found)
    print(f"part {argv[0]} of {argv[1]}: {len(names)} files, {suite.countTestCases()} tests", flush=True)
    done = unittest.TextTestRunner().run(suite)
    if empty or not names:
        print(f"no test found in: {empty or 'this part'}", file=sys.stderr)
    return 0 if done.wasSuccessful() and names and not empty else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
