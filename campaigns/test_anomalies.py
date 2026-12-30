"""Register of the anomalies: pages up to date, same content in both languages, a premature status refused."""
import copy
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import anomalies as an  # noqa: E402

DATA = json.loads((HERE / "anomalies.json").read_text(encoding="utf-8"))


class Register(unittest.TestCase):
    def changed(self, number, **fields):
        data = copy.deepcopy(DATA)
        entry = data["anomalies"][number - 1]
        for key, value in fields.items():
            entry[key] = {**entry[key], **value} if isinstance(value, dict) else value
        return data

    def refused(self, words, data):
        with self.assertRaisesRegex(ValueError, words):
            an.check(data)

    def test_the_pages_are_what_the_data_give(self):
        an.check(DATA)
        self.assertEqual(0, an.main(["--check"]))

    def test_both_languages_give_every_anomaly_once(self):
        for lang in (0, 1):
            page = an.render(DATA, lang)
            self.assertEqual([a["id"] for a in DATA["anomalies"]], sorted(line.split(" | ")[0][2:] for line in page.splitlines() if line.startswith("| ANO-")))

    def test_an_anomaly_closes_only_with_everything(self):
        self.refused("closed without", self.changed(5, closed="2026-12-29"))  # merged, not replayed
        self.refused("closed without", self.changed(14, closed="2026-12-29"))  # established, nobody responsible
        self.refused("closed without", self.changed(16, closed="2026-12-29", owner=["x", "x"]))  # replayed, no verdict
        an.check(self.changed(14, closed="2026-12-29", owner=["x", "x"]))  # the witness is accepted

    def test_a_fix_is_said_to_be_in_the_main_version_only_with_its_files(self):
        self.refused("names its files", self.changed(10, fix={"state": "main"}))
        self.refused("not found", self.changed(5, fix={"files": ["../integrations/continuity-lab/absent.py"]}))
        self.refused("no measured effect", self.changed(14, fix={"state": "unmerged", "files": []}))

    def test_a_verdict_needs_a_played_replay_and_a_report(self):
        self.refused("verdict needs", self.changed(5, verdict={"value": "gain", "text": ["x", "x"], "report": DATA["anomalies"][4]["report"]}))
        self.refused("verdict needs", self.changed(14, verdict={"report": None}))
        self.refused("unknown word", self.changed(5, verdict={"value": "corrected"}))
        self.refused("one language", self.changed(5, title=["x", " "]))


if __name__ == "__main__":
    unittest.main()
