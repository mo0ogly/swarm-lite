"""The published pre-registered reports follow from the published masked episodes, byte for byte."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS, PROTOCOLS = HERE / "results", HERE / "protocols"
REPORTS = [
    ("confirm.py", ["confirmation-20261218.family.json"], "swarm-lite-confirmation", "CONFIRMATION.md"),
    ("named_facts.py", [], "swarm-lite-named-facts", "NAMED-FACTS.md"),
    ("p001_concision.py", ["p001-concision-qwen-20261219.family.json"], "swarm-lite-concision-qwen", "CONFIRMATION.md"),
]


class Republished(unittest.TestCase):
    def test_reports_regenerate_from_published_episodes(self):
        scratch = HERE / ".test-scratch"
        scratch.mkdir(exist_ok=True)
        for script, family, root, report in REPORTS:
            with self.subTest(root=root), tempfile.TemporaryDirectory(dir=scratch) as d:
                out = Path(d) / "out.md"
                subprocess.run([sys.executable, "-I", str(HERE / script), *(str(PROTOCOLS / f) for f in family), str(out),
                                str(RESULTS / root)], check=True, capture_output=True)
                self.assertEqual(out.read_bytes(), (RESULTS / root / report).read_bytes())


if __name__ == "__main__":
    unittest.main()
