"""Write the register of campaign anomalies, in French and English, from one data file.

Usage: anomalies.py          rewrite ANOMALIES.fr.md and ANOMALIES.md
       anomalies.py --check  exit 1 when a page differs from what the data give; nothing is written

anomalies.json holds one entry per anomaly ([French, English] for each text): the case, what happens in plain words, how the defect is
known (``evidence``: observed, counted by the judge; reported, found when rereading; unverified), whether Swarm-Lite was present, the fix
(``state``: todo, unmerged, main), its test, its replay and its verdict. Counts and texts are typed from the report cited: they are not
recomputed here.

Refused (ValueError): an unknown word, a text missing in one language, a file or report that does not exist, a fix said to be on the main
version without its files, an unmerged fix that cites files of this repository, a verdict without its report, and a closed
anomaly without an owner, a merged fix, a test and a replay whose effect is established. The website reads the same file.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGES = ("ANOMALIES.fr.md", "ANOMALIES.md")
EVIDENCE = {"observed": ("observé", "observed"), "reported": ("rapporté à la relecture", "reported when rereading"), "unverified": ("non vérifié", "not verified")}
FIX = {"todo": ("à écrire", "to be written"), "unmerged": ("écrit, pas dans la version principale", "written, not in the main version"), "main": ("dans la version principale", "in the main version")}
VERDICT = {"none": ("effet non mesuré", "effect not measured"), "gain": ("effet établi", "effect established"), "open": ("non établi", "not established"),
           "no_verdict": ("aucun verdict", "no verdict"), "described": ("décrit, sans test", "described, no test"), "harm": ("effet nuisible établi", "harmful effect established")}
REPLAY = ("none", "announced", "count", "compare", "done")
STAGES = {"todo": ("Correctif à écrire", "Fix to be written"), "written": ("Correctif écrit, effet non mesuré", "Fix written, effect not measured"),
          "measured": ("Correctif joué avec un modèle, fermeture à décider", "Fix played with a model, closing to be decided"), "closed": ("Fermées", "Closed")}


def stage(a):
    """Where an anomaly stands, computed: todo, written, measured or closed. Written never means corrected."""
    if a["closed"]:
        return "closed"
    return "todo" if a["fix"]["state"] == "todo" else "written" if a["verdict"]["value"] == "none" else "measured"


def check(data):
    """ValueError on the first inconsistency (see the module docstring)."""
    ids = [a["id"] for a in data["anomalies"]]
    if ids != [f"ANO-{n:02d}" for n in range(1, len(ids) + 1)]:
        raise ValueError("the numbers must follow one another: an anomaly is never removed")
    for a in data["anomalies"]:
        fix, test, replay, verdict = a["fix"], a["test"], a["replay"], a["verdict"]
        if a["evidence"] not in EVIDENCE or fix["state"] not in FIX or verdict["value"] not in VERDICT or replay["kind"] not in REPLAY:
            raise ValueError(f"{a['id']}: unknown word")
        texts = [a["title"], a["scene"], a["count"], fix["text"], replay["text"], fix.get("limit"), a["owner"], test and test["text"], verdict["text"]]
        if any(t is not None and (len(t) != 2 or not all(x.strip() for x in t)) for t in texts):
            raise ValueError(f"{a['id']}: a text is missing in one language")
        paths = [a["report"], *a["also"], *fix["files"], *(test["files"] if test else []), replay["protocol"], verdict["report"]]
        gone = [p for p in paths if p and not (HERE / p).exists()]
        if gone:
            raise ValueError(f"{a['id']}: not found: {gone}")
        if fix["state"] == "main" and not (fix["files"] and test and test["files"]):
            raise ValueError(f"{a['id']}: a fix of the main version names its files and its tests")
        if fix["state"] != "main" and (fix["files"] or verdict["value"] != "none"):
            raise ValueError(f"{a['id']}: a fix that is not in the main version has no file here and no measured effect")
        if (verdict["value"] == "none") != (verdict["report"] is None) or (verdict["value"] != "none") != (replay["kind"] == "done"):
            raise ValueError(f"{a['id']}: a verdict needs a replay that was played, and its report")
        if a["closed"] and not (a["owner"] and fix["state"] == "main" and verdict["value"] == "gain"):
            raise ValueError(f"{a['id']}: closed without an owner, a merged fix or an established effect")


def render(data, lang):
    """The register in French (0) or English (1)."""
    say = lambda a, b: (a, b)[lang]
    cap = lambda text: text[0].upper() + text[1:]
    link = lambda path, name: f"[{name}]({path})"
    every = data["anomalies"]
    count = lambda s: sum(stage(a) == s for a in every)
    opened = len(every) - count("closed")
    day = say(f"{int(data['as_of'][8:])} décembre {data['as_of'][:4]}", f"{int(data['as_of'][8:])} December {data['as_of'][:4]}") if data["as_of"][5:7] == "12" else data["as_of"]
    out = say("# Registre des anomalies de campagne\n\n[English](ANOMALIES.md) · [Règle](../rules/campaign-anomalies.fr.md) · [Page illustrée](https://mo0ogly.github.io/swarm-lite/fr/anomalies/)\n\n"
              "Une anomalie est un défaut vu dans une campagne. Elle sert à améliorer Swarm-Lite. Elle ne se ferme qu'avec un responsable, un correctif **du produit**, un test et un rejeu dont l'effet est établi. Une garde écrite pour le banc ne suffit pas.\n\n",
              "# Register of campaign anomalies\n\n[Français](ANOMALIES.fr.md) · [Rule](../rules/campaign-anomalies.en.md) · [Illustrated page](https://mo0ogly.github.io/swarm-lite/en/anomalies/)\n\n"
              "An anomaly is a defect seen in a campaign. Its purpose is to improve Swarm-Lite. It closes only with an owner, a fix **of the product**, a test, and a replay whose effect is established. A guard written for the bench is not enough.\n\n")
    out += say(f"**État au {day} : {opened} ouvertes, {count('closed')} fermée{'s' if count('closed') > 1 else ''}.**\n\n", f"**State on {day}: {opened} open, {count('closed')} closed.**\n\n")
    out += "".join(f"- {STAGES[s][lang]}{say(' : ', ': ')}{count(s)}\n" for s in ("todo", "written", "measured"))
    out += say("\n« Écrit » ne veut pas dire « corrigé ». Page produite par `anomalies.py` depuis `anomalies.json` ; ne pas la modifier à la main.\n",
               "\n\"Written\" does not mean \"corrected\". Page written by `anomalies.py` from `anomalies.json`; do not edit it by hand.\n")
    for s in STAGES:
        rows = [a for a in every if stage(a) == s]
        if not rows:
            continue
        out += f"\n## {STAGES[s][lang]}\n\n" + say("| N° | Cas | Défaut | Correctif du produit | Test | Rejeu | Effet | Responsable |\n", "| No. | Case | Defect | Product fix | Test | Replay | Effect | Owner |\n") + "|---" * 8 + "|\n"
        for a in rows:
            fix, test, replay, verdict = a["fix"], a["test"], a["replay"], a["verdict"]
            known = EVIDENCE[a["evidence"]][lang] + ("" if a["product_present"] else say(" ; Swarm-Lite n'était pas présent", "; Swarm-Lite was not present"))
            cells = [a["id"], a["case"], f"**{a['title'][lang]}.** {cap(a['count'][lang])} ({known} ; {link(a['report'], 'rapport')})" if lang == 0 else f"**{a['title'][lang]}.** {cap(a['count'][lang])} ({known}; {link(a['report'], 'report, in French')})",
                     f"{fix['text'][lang]} (**{FIX[fix['state']][lang]}**" + (f", [PR {fix['pr']}](https://github.com/mo0ogly/swarm-lite/pull/{fix['pr']})" if fix["pr"] else "") + ")" + (say(f" ; limite : {fix['limit'][0]}", f"; limit: {fix['limit'][-1]}") if fix.get("limit") else ""),
                     say(" ; ", "; ").join([*(link(p, f"`{Path(p).name}`") for p in (test["files"] if test else [])), *([test["text"][lang]] if test and test["text"] else [])]) or "—",
                     replay["text"][lang] + (f" ({link(replay['protocol'], say('protocole', 'protocol, in French'))})" if replay["protocol"] else ""),
                     f"**{VERDICT[verdict['value']][lang]}**" + (f". {verdict['text'][lang]}" if verdict["text"] else ""), a["owner"][lang] if a["owner"] else say("**à désigner**", "**to be named**")]
            out += "| " + " | ".join(cells) + " |\n"
    out += say("\n**Limites.** « Observé » : compté par le juge du banc. « Rapporté » : trouvé en relisant les essais, par l'auteur du banc. Quand Swarm-Lite n'était pas présent, le défaut est vu, mais l'écart du produit est une déduction. "
               "Un test sur des réponses enregistrées montre que le contrôle voit la faute, pas que l'agent la corrige ensuite. Chaque rejeu demande un protocole figé et l'accord de l'opérateur. Les anciennes études ont été relevées dans leurs rapports, pas dans toutes les traces.\n",
               "\n**Limits.** \"Observed\": counted by the judge of the bench. \"Reported\": found when rereading the trials, by the author of the bench. When Swarm-Lite was not present, the defect is seen, but the gap of the product is a deduction. "
               "A test on recorded answers shows that the check sees the fault, not that the agent then corrects it. Each replay needs a frozen protocol and the operator's approval. The older studies were taken from their reports, not from every trace.\n")
    return out


def main(argv):
    if argv not in ([], ["--check"]):
        print("usage: anomalies.py [--check]", file=sys.stderr)
        return 2
    data = json.loads((HERE / "anomalies.json").read_text(encoding="utf-8"))
    check(data)
    stale = []
    for lang, name in enumerate(PAGES):
        text = render(data, lang)
        if not argv:
            (HERE / name).write_text(text, encoding="utf-8")
        elif (HERE / name).read_text(encoding="utf-8") != text:
            stale.append(name)
    print(f"{len(data['anomalies'])} anomalies" + (f", out of date: {', '.join(stale)}" if stale else ""))
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
