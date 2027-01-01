"""Matrix of the cases: pages up to date, same content in both languages, inconsistent data refused."""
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
DEFERRED = {"name": "différée / deferred", "state": "proposed", "ref": "schemas/cas-9{l}#P1-09", "owner": ["quelqu’un", "someone"], "trigger": ["un jour", "one day"]}
CASES = {p.stem for p in (HERE / "../docs/campaigns/cases").glob("*.md")}


class Matrix(unittest.TestCase):
    def test_the_pages_are_what_the_data_give(self):
        cm.check(DATA)
        self.assertEqual(0, cm.main(["--check"]))

    def test_each_table_has_the_21_cases_once_in_both_languages(self):
        for lang in (0, 1):
            page = re.split(r"\n## (?:Variantes reportées|Deferred variants)", cm.render(DATA, lang))
            self.assertEqual((2, sum(v["state"] == "proposed" for e in DATA.values() for v in e["variants"])), (len(page), page[1].count("cas-8") + page[1].count("cas-9")))  # each deferred variant with its page
            rows = re.findall(r"^\| \[?([A-Z][0-9-]+)\b", page[0], re.M)
            self.assertEqual((21, 63), (len(CASES), len(rows)))  # the starting cases; the count of all of them is tested below
            for n in range(3):
                self.assertEqual(CASES, set(rows[21 * n:21 * n + 21]))

    def test_every_launcher_is_a_case_and_the_number_is_never_typed(self):
        every = cm.catalogue(DATA)
        launchers = {p.stem for p in (HERE / "run").glob("*.sh")} - {"lib", "series"}
        ids = [x["id"] for x in every]
        self.assertEqual(len(set(ids)), len(ids))
        self.assertEqual(launchers, {i.split()[0] for i in ids})
        self.assertEqual(len(launchers) - 1 + 14, len(every))  # MAST is one launcher for 14 traps
        self.assertEqual(sum(1 for _ in HERE.glob("results/*/*/*/episodes/*.json")), sum(x["trials"] for x in every))  # interrupted ones included
        for lang, title in ((0, f"# Les {len(every)} cas"), (1, f"# The {len(every)} cases")):
            page = cm.render(DATA, lang)
            self.assertTrue(page.startswith(title))
            self.assertEqual([], [i for i in ids if f"[{i}](run/{i}.sh) (" not in page and not i.startswith("MAST")])
        lone = copy.deepcopy(DATA)
        lone["H05"]["run"] = [r for r in lone["H05"]["run"] if r != "H05-cible"]
        with self.assertRaisesRegex(ValueError, "belong to no case.*H05-cible"):
            cm.catalogue(lone)

    def test_the_readme_gives_the_count_and_figures_that_its_reports_hold(self):
        for lang, name in enumerate(cm.READMES):
            text = (HERE / name).read_text(encoding="utf-8")
            self.assertEqual(text, cm.readme(text, DATA, lang))
            every, (variants, invoices) = cm.catalogue(DATA), cm.unlaunched(DATA, cm.catalogue(DATA))
            self.assertEqual((["chemin lu", "P0-02-reprise-R2", "P0-02-reprise-V3", "format inconnu"], ["silent-payer"]), (variants, invoices))
            self.assertIn(f"**{len(every) + len(variants) + len(invoices)} ", text)
            self.assertIn(f" {len(every)} ", text.split(cm.MARKS[0])[1].split(cm.MARKS[1])[0])
            rows = re.findall(r"^\| \[[^]]+\]\((campaigns/results/[^)]+)\) \| ([^|]+) \|", text, re.M)
            self.assertEqual(5, len(rows))
            for report, result in rows:
                source = (HERE.parent / report).read_text(encoding="utf-8")
                for a, b in re.findall(r"(\d+)/(\d+)", result):
                    self.assertTrue(re.search(rf"(?<!\d){a}(?:/| sur ){b}(?!\d)", source), (report, a, b))
            with self.assertRaises(ValueError):
                cm.readme(text.replace(cm.MARKS[1], ""), DATA, lang)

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
        cm.check(broken(lambda d: d["P1-09"]["variants"].append(DEFERRED)))  # a complete one is accepted
        for name, change in {
            "a case is missing": lambda d: d.pop("H04"),
            "a case is unknown": lambda d: d.update(H99=d["H04"]),
            "a text is empty in English": lambda d: d["H04"]["rule"].__setitem__(1, " "),
            "a protocol does not exist": lambda d: d["H04"]["protocols"].append("none.md"),
            "a state is unknown": lambda d: d["H04"].update(state="proven"),
            "a result is claimed without a folder": lambda d: d["H04"].update(results=[]),
            "a deferred variant has no trigger": lambda d: d["P1-09"]["variants"].append({k: v for k, v in DEFERRED.items() if k != "trigger"}),
            "a deferred variant has no page": lambda d: d["P1-09"]["variants"].append(DEFERRED | {"ref": ""}),
            "a published variant is still said to be queued": lambda d: next(v for v in d["P0-05"]["variants"] if v["name"].startswith("P0-05-crise")).update(state="queued"),
            "published episodes are denied": lambda d: d["H01"].update(state="none"),
        }.items():
            with self.subTest(name=name), self.assertRaises(ValueError):
                cm.check(broken(change))


if __name__ == "__main__":
    unittest.main()
