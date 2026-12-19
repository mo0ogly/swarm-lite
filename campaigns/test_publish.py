"""publish_results.py carries the root reports (results index, confirmation, bilans), masked."""
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish_results  # noqa: E402


class RootReports(unittest.TestCase):
    def test_confirmation_and_bilans_are_published_masked(self):
        scratch = Path(__file__).resolve().parent / ".test-scratch" / "publish-root"
        shutil.rmtree(scratch, ignore_errors=True)
        root = scratch / "raw" / "conf"
        root.mkdir(parents=True)
        (root / "RESULTATS.md").write_text("index\n")
        (root / "CONFIRMATION.md").write_text("verdict /home/someone/x\n")
        (root / "NAMED-FACTS.md").write_text("nf\n")
        (root / "BILAN-20261219.md").write_text("bilan\n")
        (root / "notes.md").write_text("private\n")
        dest = scratch / "out"
        dest.mkdir()
        publish_results.publish(dest, [root])
        base = dest / "conf"
        self.assertEqual(sorted(p.name for p in base.glob("*.md")),
                         ["BILAN-20261219.md", "CONFIRMATION.md", "NAMED-FACTS.md", "RESULTATS.md"])
        self.assertNotIn("/home/", (base / "CONFIRMATION.md").read_text())
        self.assertEqual(len((base / "source.sha256").read_text().split("\n")) - 1, 4)
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
