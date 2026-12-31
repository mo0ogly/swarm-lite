"""campaign_notes.py: a sheet per campaign, notes kept, nothing overwritten by surprise."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"
sys.path.insert(0, str(HERE))
import campaign_notes as notes  # noqa: E402
import series  # noqa: E402


class CampaignNotes(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def run_it(self, *more):
        with redirect_stdout(io.StringIO()) as out:
            return notes.main([str(self.folder), *more]), out.getvalue()

    def test_one_sheet_per_campaign_and_the_notes_stay(self):
        self.assertTrue(self.run_it("--check")[0])
        self.assertEqual([], list(self.folder.iterdir()))  # --check writes nothing
        self.assertEqual(0, self.run_it()[0])
        data = series.load()
        ids = {notes.name(c, data) for c in data["series"]}
        self.assertEqual(len(data["series"]), len(ids))
        self.assertEqual(ids | {notes.BOARD}, {p.stem for p in self.folder.glob("*.md")})
        sheet = self.folder / f"{min(ids)}.md"
        text = sheet.read_text(encoding="utf-8")
        sheet.write_text(text.replace("# ", "# périmé ", 1) + "ma remarque\n", encoding="utf-8")
        self.assertTrue(self.run_it("--check")[0])
        self.run_it()
        self.assertEqual(text + "ma remarque\n", sheet.read_text(encoding="utf-8"))
        self.assertFalse(self.run_it("--check")[0])

    def test_a_sheet_without_its_line_is_refused_and_nothing_is_written(self):
        self.run_it()
        broken, other = sorted(self.folder.glob("*.md"))[:2]
        broken.write_text("texte d'une personne\n", encoding="utf-8")
        other.write_text("ancien\n" + notes.NOTES, encoding="utf-8")
        with self.assertRaises(ValueError):
            self.run_it()
        self.assertEqual("texte d'une personne\n", broken.read_text(encoding="utf-8"))
        self.assertEqual("ancien\n" + notes.NOTES, other.read_text(encoding="utf-8"))

    def test_a_campaign_without_a_result_says_so(self):
        data = series.load()
        for c in data["series"]:
            if c.get("declared"):
                text = notes.sheets()[f"{notes.name(c, data)}.md"]
                self.assertIn("Aucun résultat", text)
                self.assertIn(c["declared"]["as_of"], text)


if __name__ == "__main__":
    unittest.main()
