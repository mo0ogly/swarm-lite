"""Campaigns and their versions: which protocol each published folder follows, what it compared, and where it stands.

Usage: series.py          rewrite CAMPAIGNS.fr.md and CAMPAIGNS.md
       series.py --check  exit 1 when a page differs from what the data give; nothing is written

series.json holds one entry per campaign, in order. A campaign is one frozen protocol. In each case line it takes the next number: C1, C2, C3.
Trials redone, or witnesses played apart, under the same protocol are extra ``folders`` of the same campaign, never a new number. New entries go
at the end, so that a number never changes. Read elsewhere and never typed: published (a folder exists), superseded (``superseded_by``
names the successor), the trials, the commit and the client (manifests). Typed, with its date: prepared, queued or running, which
this repository cannot prove. Series played before the protocols existed are listed under ``exploration`` and have no number.

A comparison quotes one line of its report (``proof``). Refused (ValueError): a quotation absent from the report, counts or a reading
that do not follow from it, a folder or a protocol that belongs to nothing or to two campaigns, a declared state for a published campaign,
a state without a date, a text missing in one language, a successor that comes earlier.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREFIX = "swarm-lite-"
PAGES = ("CAMPAIGNS.fr.md", "CAMPAIGNS.md")
DECLARED = {"prepared": ("préparée", "prepared"), "queued": ("en file", "queued"), "running": ("en cours", "running")}
STATES = {**DECLARED, "published": ("publiée", "published"), "superseded": ("remplacée", "superseded")}
READING = {"open": r"non établi|n’est pas établi", "gain": r"moins de|fait mieux", "harm": r"plus de défauts|fait moins bien", "no_verdict": r"[Aa]ucun verdict"}
NOT_A_CAMPAIGN = re.compile(r"-(DRAFT|DEVIATIONS)\.md$")
WORDS = {"gain": ("effet établi", "effect established"), "open": ("non établi", "not established"), "harm": ("effet nuisible établi", "harm established"), "no_verdict": ("aucun verdict", "no verdict")}


def load():
    return json.loads((HERE / "series.json").read_text(encoding="utf-8"))


def state(entry):
    """published, superseded, or the declared state."""
    return "superseded" if entry.get("superseded_by") else "published" if entry["folders"] else entry["declared"]["state"]


def numbers(data):
    """{campaign id: {case line: number}}, counted in the order of the file."""
    seen, out = {}, {}
    for s in data["series"]:
        out[s["id"]] = {}
        for line in s["lines"]:
            seen[line] = out[s["id"]][line] = seen.get(line, 0) + 1
    return out


def has_counts(proof, pair, report):
    """The defects of ``pair`` are written in the quotation, as 18/20 or 18 sur 20, or as their complement (2 successes out of 20). A quotation
    without any fraction must hold both numbers; one that gives the reading alone (declared approval) leaves the counts to the rest of the report."""
    k, n = pair
    said = lambda text: any(re.search(rf"(?<!\d){x}(?:/| sur ){n}(?!\d)", text) for x in (k, n - k))
    if re.search(r"\d(?:/| sur )\d", proof):
        return said(proof)
    numbers = re.findall(r"\d+", proof)
    return (str(k) in numbers and str(n) in numbers) or said(report)


def check(data, line_of=None):
    """ValueError on the first inconsistency (see the module docstring). ``line_of`` gives the case line of a launcher name."""
    ids = [s["id"] for s in data["series"]]
    folders = [f for s in data["series"] for f in s["folders"]] + data["exploration"]
    protocols = [s["protocol"] for s in data["series"]] + list(data["other_protocols"])
    for name, items, there in (("folder", folders, {p.name.removeprefix(PREFIX) for p in (HERE / "results").iterdir() if p.is_dir()}),
                               ("protocol", protocols, {p.name for p in (HERE / "protocols").glob("*.md") if not NOT_A_CAMPAIGN.search(p.name)}), ("campaign", ids, set(ids))):
        twice = sorted({x for x in items if items.count(x) > 1})
        if twice or set(items) != there:
            raise ValueError(f"{name}: twice {twice}, unknown {sorted(set(items) - there)}, in no campaign {sorted(there - set(items))}")
    for i, s in enumerate(data["series"]):
        who = s["id"]
        if bool(s["folders"]) == bool(s.get("declared")):
            raise ValueError(f"{who}: published, or a declared state, not both and not neither")
        if s.get("declared") and (s["declared"]["state"] not in DECLARED or not re.fullmatch(r"20\d\d-\d\d-\d\d", s["declared"].get("as_of", ""))):
            raise ValueError(f"{who}: a declared state needs a known word and its date")
        sup = s.get("superseded_by")
        if sup and (sup["by"] not in ids[i + 1:] or not all(x.strip() for x in sup["reason"]) or not (HERE / sup["source"]).exists()):
            raise ValueError(f"{who}: superseded by a later campaign, for a stated reason, with a source")
        if line_of and s["folders"]:
            played = {line_of(p.name) for f in s["folders"] for p in (HERE / "results" / f"{PREFIX}{f}").iterdir() if p.is_dir() and not p.name.startswith("series-")}
            if played != set(s["lines"]):
                raise ValueError(f"{who}: lines {s['lines']}, played {sorted(played)}")
        if "question" not in s:
            continue  # campaign of before 23 December: described study by study in the audit
        texts = [s["question"], s["compared"], s["plain"], s["not_proved"], s.get("described"), *(c["what"] for c in s["comparisons"])]
        if any(t is not None and (len(t) != 2 or not all(x.strip() for x in t)) for t in texts):
            raise ValueError(f"{who}: a text is missing in one language")
        if s["folders"] and not s["comparisons"] and not s.get("described"):
            raise ValueError(f"{who}: published without a comparison or a description")
        for c in s["comparisons"]:
            report, where = (HERE / c["report"]).read_text(encoding="utf-8"), f"{who}, {c['treatment']} against {c['control']}"
            if c["subject"] not in ("product", "bench") or c["verdict"] not in READING:
                raise ValueError(f"{where}: unknown word")
            if c["proof"] not in report:
                raise ValueError(f"{where}: the quotation is not in the report")
            if not re.search(READING[c["verdict"]], c["proof"]) and not (c["verdict"] == "open" and re.search(READING["open"], report)):
                raise ValueError(f"{where}: the quotation does not say {c['verdict']}")
            if c["verdict"] in ("gain", "harm") and not (c["p"] is not None and c["p"] < 0.05):
                raise ValueError(f"{where}: an established effect has a corrected p under 0.05")
            if not all(has_counts(c["proof"], c[side], report) for side in ("treated", "controlled")):
                raise ValueError(f"{where}: the counts are not those of the quotation")


def render(data, lang):
    """List of the campaigns by case line, in French (0) or English (1)."""
    say, n = (lambda a, b: (a, b)[lang]), numbers(data)
    out = say("# Les campagnes et leurs versions\n\n[English](CAMPAIGNS.md) · [État des campagnes](results/STATUS.md) · [Défauts trouvés](ANOMALIES.fr.md) · [Règle](../rules/campaign-presentation.fr.md)\n\n"
              "Une campagne suit un protocole écrit et figé avant le premier essai. Dans chaque cas, les campagnes sont numérotées dans l'ordre : C1, C2, C3. Changer le cas, les équipements, le juge, le modèle ou le plan demande un nouveau protocole, donc un nouveau numéro. "
              "Des essais refaits selon le même protocole complètent la même campagne. « P0-04v2 » désigne une version du **cas**, pas de la campagne.\n\nUn état « préparée », « en file » ou « en cours » est déclaré à une date : ce dépôt ne peut pas le prouver. Page produite par `series.py` ; ne pas la modifier à la main.\n",
              "# The campaigns and their versions\n\n[Français](CAMPAIGNS.fr.md) · [State of the campaigns](results/STATUS.en.md) · [Defects found](ANOMALIES.md) · [Rule](../rules/campaign-presentation.en.md)\n\n"
              "A campaign follows a protocol written and frozen before the first trial. In each case the campaigns are numbered in order: C1, C2, C3. Changing the case, the setups, the judge, the model or the plan asks for a new protocol, hence a new number. "
              "Trials redone under the same protocol complete the same campaign. \"P0-04v2\" names a version of the **case**, not of the campaign.\n\nA state \"prepared\", \"queued\" or \"running\" is declared on a date: this repository cannot prove it. Page written by `series.py`; do not edit it by hand.\n")
    for line in sorted({x for s in data["series"] for x in s["lines"]}):
        out += f"\n## {line}\n\n" + say("| Campagne | État | Protocole figé | Résultats | Ce qui en sort |\n", "| Campaign | State | Frozen protocol | Results | What came out |\n") + "|---" * 5 + "|\n"
        for s in data["series"]:
            if line not in s["lines"]:
                continue
            now = STATES[state(s)][lang] + (f" ({s['declared']['as_of']})" if s.get("declared") else "")
            if s.get("superseded_by"):
                now += say(" par ", " by ") + ", ".join(f"C{k}" for x, k in n[s["superseded_by"]["by"]].items() if x == line)
            verdicts = "; ".join(f"`{c['treatment']}` / `{c['control']}` ({c['what'][lang]}): {c['treated'][0]}/{c['treated'][1]}, {c['controlled'][0]}/{c['controlled'][1]}, **{WORDS[c['verdict']][lang]}**" + ("" if c["subject"] == "product" else say(", contrôle du banc", ", check of the bench"))
                                 for c in s.get("comparisons", []) if len(s["lines"]) == 1 or not c.get("case") or c["case"].startswith(line))
            came = verdicts or (say("Décrit, sans test : ", "Described, no test: ") + s["described"][lang] if s.get("described") else say("aucun résultat", "no result") if s.get("declared") else say("voir l'[audit](results/AUDIT-20261223.md)", "see the [audit, in French](results/AUDIT-20261223.md)"))
            out += (f"| **C{n[s['id']][line]}** | {now} | [{s['protocol'].removesuffix('.md')}](protocols/{s['protocol']}) | "
                    + (" + ".join(f"[{f}](results/{PREFIX}{f}/)" for f in s["folders"]) or "—") + f" | {came} |\n")
    out += say("\n## Sans numéro\n\nSéries exploratoires, jouées avant les protocoles figés ou en dehors d'eux : ", "\n## Without a number\n\nExploratory series, played before the frozen protocols or outside them: ")
    out += ", ".join(f"[{f}](results/{PREFIX}{f}/)" for f in data["exploration"]) + say(". Elles ont été relues par l'[audit](results/AUDIT-20261223.md).\n\nAutres protocoles :\n\n", ". They were reviewed by the [audit, in French](results/AUDIT-20261223.md).\n\nOther protocols:\n\n")
    return out + "".join(f"- [{p.removesuffix('.md')}](protocols/{p}){say(' : ', ': ')}{why[lang]}\n" for p, why in data["other_protocols"].items())


def main(argv):
    if argv not in ([], ["--check"]):
        print("usage: series.py [--check]", file=sys.stderr)
        return 2
    data, stale = load(), []
    check(data)
    for lang, name in enumerate(PAGES):
        text = render(data, lang)
        if not argv:
            (HERE / name).write_text(text, encoding="utf-8")
        elif not (HERE / name).exists() or (HERE / name).read_text(encoding="utf-8") != text:
            stale.append(name)
    print(f"{len(data['series'])} campaigns" + (f", out of date: {', '.join(stale)}" if stale else ""))
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
