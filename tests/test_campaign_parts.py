"""The parts of the campaign tests cover every file once (scripts/campaign_tests.py, .github/workflows/test.yml)."""
import importlib.util
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("campaign_tests", ROOT / "scripts" / "campaign_tests.py")
parts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parts)


class Parts(unittest.TestCase):
    def test_every_file_once(self):
        every = sorted(p.name for p in (ROOT / "campaigns").glob("test_*.py"))
        for n in (1, 3, 4):
            self.assertEqual(every, sorted(f for i in range(1, n + 1) for f in parts.files(i, n)))

    def test_the_workflow_runs_all_the_parts(self):
        text = (ROOT / ".github" / "workflows" / "test.yml").read_text(encoding="utf-8")
        listed = [int(x) for x in re.search(r"part: \[([\d, ]+)\]", text).group(1).split(",")]
        total = int(re.search(r"campaign_tests\.py \$\{\{ matrix\.part \}\} (\d+)", text).group(1))
        self.assertEqual(list(range(1, total + 1)), listed)

    def test_bad_usage_is_refused(self):
        for bad in ([], ["0", "3"], ["4", "3"], ["x", "3"]):
            self.assertEqual(2, parts.main(bad))


if __name__ == "__main__":
    unittest.main()
