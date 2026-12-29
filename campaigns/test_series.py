"""Campaigns and their versions: pages up to date, numbers in order, and a verdict that its report does not give refused."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import series  # noqa: E402

DATA = series.load()


class Campaigns(unittest.TestCase):
    def refused(self, words, change):
        data = copy.deepcopy(DATA)
        change({s["id"]: s for s in data["series"]}, data)
        with self.assertRaisesRegex(ValueError, words):
            series.check(data)

    def test_the_pages_are_what_the_data_give(self):
        series.check(DATA)
        self.assertEqual(0, series.main(["--check"]))

    def test_numbers_follow_the_order_of_the_file(self):
        self.assertEqual({"a": {"X": 1}, "b": {"X": 2, "Y": 1}}, series.numbers({"series": [{"id": "a", "lines": ["X"]}, {"id": "b", "lines": ["X", "Y"]}]}))

    def test_a_folder_or_a_protocol_belongs_to_one_campaign(self):
        self.refused("folder: .*p004-compare-refaits", lambda by, data: by["p004-compare"]["folders"].remove("p004-compare-refaits"))
        self.refused("folder: twice", lambda by, data: by["d02-compare"]["folders"].append("p004-compare"))
        self.refused("protocol: .*ano-05", lambda by, data: data["series"].remove(by["ano-05-replay"]))

    def test_a_verdict_follows_from_the_quoted_line(self):
        def put(key, value):
            return lambda by, data: by["p004-compare"]["comparisons"][0].__setitem__(key, value)
        self.refused("does not say gain", lambda by, data: by["p004-compare"]["comparisons"][0].update(verdict="gain", p=0.01))
        self.refused("not in the report", put("proof", "| lite contre temoin | 2/20 | 16/20 | non établi |"))
        self.refused("counts are not", put("treated", [8, 20]))
        self.refused("corrected p", lambda by, data: by["p004-compare"]["comparisons"][1].update(p=0.2))

    def test_a_declared_state_has_a_date_and_no_results(self):
        self.refused("its date", lambda by, data: by["ano-05-replay"].update(declared={"state": "running"}))
        self.refused("known word", lambda by, data: by["ano-05-replay"].update(declared={"state": "done", "as_of": "2026-12-29"}))
        self.refused("not both", lambda by, data: by["p004-compare"].update(declared={"state": "running", "as_of": "2026-12-29"}))

    def test_a_successor_comes_later(self):
        self.refused("later campaign", lambda by, data: by["d02-compare"].update(superseded_by={"by": "h04-compare", "reason": ["x", "x"], "source": "results/STATUS.md"}))


if __name__ == "__main__":
    unittest.main()
