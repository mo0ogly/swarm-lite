"""Matrix of the 21 cases: pages up to date, same content in both languages, inconsistent data refused."""
import copy
import json
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import case_matrix as cm  # noqa: E402

DATA = json.loads((HERE / "case_matrix.json").read_text(encoding="utf-8"))
CASES = {p.stem for p in (HERE / "../docs/campaigns/cases").glob("*.md")}


class Matrix(unittest.TestCase):
    def test_the_pages_are_what_the_data_give(self):
        cm.check(DATA)
        self.assertEqual(0, cm.main(["--check"]))

    def test_each_table_has_the_21_cases_once_in_both_languages(self):
        for lang in (0, 1):
            page = re.split(r"\n## (?:Variantes reportées|Deferred variants)", cm.render(DATA, lang))
            self.assertEqual((2, 3), (len(page), page[1].count("cas-8") + page[1].count("cas-9")))  # the three deferred variants, each with its page
            rows = re.findall(r"^\| \[?([A-Z][0-9-]+)\b", page[0], re.M)
            self.assertEqual((21, 63), (len(CASES), len(rows)))
            for n in range(3):
                self.assertEqual(CASES, set(rows[21 * n:21 * n + 21]))

    def test_both_languages_cite_the_same_sources(self):
        def cited(lang):
            links = re.findall(r"\]\(([^)#]+)", cm.render(DATA, lang).split("## 1.")[1])
            for link in links:
                if link.endswith((".fr.md", ".en.md")):
                    self.assertTrue((HERE / link).is_file(), link)
            return [re.sub(r"\.(?:fr|en)\.md$", ".md", x) for x in links]
        self.assertEqual(cited(0), cited(1))

    def test_inconsistent_data_are_refused(self):
        def broken(change):
            d = copy.deepcopy(DATA)
            change(d)
            return d
        for name, change in {
            "a case is missing": lambda d: d.pop("H04"),
            "a case is unknown": lambda d: d.update(H99=d["H04"]),
            "a text is empty in English": lambda d: d["H04"]["rule"].__setitem__(1, " "),
            "a protocol does not exist": lambda d: d["H04"]["protocols"].append("none.md"),
            "a state is unknown": lambda d: d["H04"].update(state="proven"),
            "a result is claimed without a folder": lambda d: d["H04"].update(results=[]),
            "a deferred variant has no trigger": lambda d: d["P1-09"]["variants"][0].pop("trigger"),
            "a deferred variant has no page": lambda d: next(v for v in d["P0-05"]["variants"] if v["state"] == "proposed").update(ref=""),
            "published episodes are denied": lambda d: d["H01"].update(state="none"),
        }.items():
            with self.subTest(name=name), self.assertRaises(ValueError):
                cm.check(broken(change))


if __name__ == "__main__":
    unittest.main()
