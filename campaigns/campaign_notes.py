"""Write one Markdown sheet per campaign, and a board that lists them, in a folder of your choice (for instance an Obsidian vault).

Usage: campaign_notes.py FOLDER            write or refresh the sheets (French)
       campaign_notes.py FOLDER --check    exit 1 when a sheet is missing or out of date; nothing is written

Everything above the line ``NOTES`` comes from series.json, anomalies.json, case_matrix.json and the published folders. What a person writes
below that line is kept at each refresh. A sheet whose line was removed is refused (ValueError), never overwritten. No sheet is ever deleted: one
that belongs to no campaign is named on the output. The sheets repeat no count that the published reports do not give. They launch nothing.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import case_matrix  # noqa: E402
import series  # noqa: E402

SITE = "https://mo0ogly.github.io/swarm-lite/fr/"
REPO = "https://github.com/mo0ogly/swarm-lite/"
NOTES = "%% Au-dessus : écrit par campaign_notes.py. En dessous : tes notes, gardées à chaque mise à jour. %%\n"
BOARD = "Tableau de bord des campagnes"
GROUPS = (("running", "En cours"), ("queued", "En file"), ("prepared", "Préparées, départ à autoriser"), ("published", "Publiées"), ("superseded", "Archives : remplacées"))
VERDICT = {"gain": "effet établi", "open": "non établi", "harm": "effet nuisible établi", "no_verdict": "aucun verdict"}


def title(c):
    """Question of the campaign, or the title of its protocol for the older ones."""
    if c.get("question"):
        return c["question"][0]
    first = (HERE / "protocols" / c["protocol"]).read_text(encoding="utf-8").splitlines()[0]
    return first.lstrip("# ").strip()


def name(c, data):
    """File name of a sheet, without its suffix: the case and the number, then the identifier."""
    numbers = series.numbers(data)[c["id"]]
    return f"Campagne {' et '.join(f'{x} C{n}' for x, n in numbers.items()) if len(numbers) < 3 else f'{len(numbers)} cas'} — {c['id']}"


def trials(c):
    """Published episodes of the campaign, interrupted ones included."""
    return sum(1 for f in c["folders"] for _ in HERE.glob(f"results/{series.PREFIX}{f}/*/*/episodes/*.json"))


def reports(c):
    """(folder, report) of each report of the campaign, the main one first."""
    found = [(f, p.name) for f in c["folders"] for p in sorted((HERE / f"results/{series.PREFIX}{f}").glob("*.md")) if p.name != "RESULTATS.md"]
    return sorted(found, key=lambda x: not x[1].startswith("RAPPORT"))


def sheet(c, data, defects):
    """Text of one sheet, without the notes."""
    state, label = series.state(c), series.STATES[series.state(c)][0]
    dated = f", déclarée le {c['declared']['as_of']}" if c.get("declared") else ""
    names = ", ".join(f"{line} C{n}" for line, n in series.numbers(data)[c["id"]].items())
    out = f"---\ntags: [swarm-lite, campagne]\ncampagne: {c['id']}\netat: {label}\n---\n\n# {title(c)}\n\n[[{BOARD}]]\n\n"
    out += f"**{label.capitalize()}**{dated} · {names} · " + (f"{c['trials']} essais prévus" if c.get("declared") else f"{trials(c)} fiches d'essai publiées") + "\n\n"
    if c.get("question"):
        out += f"## Résultat\n\n{c['plain'][0]}\n\n"
        out += "".join(f"- **{VERDICT[k['verdict']].capitalize()}** ({'Swarm-Lite' if k['subject'] == 'product' else 'contrôle du banc, pas Swarm-Lite'}) : `{k['treatment']}` {'/'.join(map(str, k['treated']))} contre `{k['control']}` {'/'.join(map(str, k['controlled']))}. Erreur comptée : {k['what'][0]}.\n"
                       for k in c["comparisons"])
        out += f"\n## Ce que cela ne prouve pas\n\n{c['not_proved'][0]}\n\n## Ce qui est comparé\n\n{c['compared'][0]}\n\n"
    else:
        out += "## Résultat\n\nCampagne ancienne : son résultat est jugé étude par étude dans l'audit du 23 décembre.\n\n"
    if c.get("superseded_by"):
        out += f"**Remplacée par** [[{name(next(x for x in data['series'] if x['id'] == c['superseded_by']['by']), data)}]]. {c['superseded_by']['reason'][0]}\n\n"
    out += "## Défauts et réessais\n\n" + ("".join(f"- **{a['id']}**, {a['title'][0]}. Correctif : {a['fix']['text'][0]}. Réessai : {a['replay']['text'][0]}.\n" for a in defects) or "Aucun défaut inscrit pour cette campagne.\n")
    out += "\n## Liens\n\n" + (f"- Fiche du site : [{c['id']}]({SITE}campaigns/{c['id']}/)\n" if c.get("question") else "")
    out += f"- Protocole : [{c['protocol'][:-3]}]({REPO}blob/main/campaigns/protocols/{c['protocol']})\n"
    out += "".join(f"- Analyse : [{r[:-3]}]({REPO}blob/main/campaigns/results/{series.PREFIX}{f}/{r})\n" for f, r in reports(c))
    out += "".join(f"- Cas {x} : [fiche]({SITE}cases/{x}/)\n" for x in c["lines"] if re.fullmatch(r"(P\d-|[A-Z])\d\d", x))
    return out + "\n"


def board(data, matrix):
    """Text of the board, without the notes."""
    every = case_matrix.catalogue(matrix)
    waiting = [x for x in every if not x["trials"]]
    out = f"# {BOARD}\n\n**TOUS LES SCÉNARIOS DE SWARM-LITE DOIVENT ÊTRE ÉPROUVÉS EN CAMPAGNE.** [La règle]({REPO}blob/main/rules/every-scenario-campaign.fr.md) · [Tableau de bord du site]({SITE}dashboard/)\n\n"
    out += f"**{len(every)} cas codés, {len(waiting)} attendent leur premier essai avec un modèle.** {len(data['series'])} campagnes.\n\n"
    for key, heading in GROUPS:
        mine = [c for c in data["series"] if series.state(c) == key]
        out += f"## {heading} : {len(mine)}\n\n" + ("".join(f"- [[{name(c, data)}]] · {title(c)}" + (f" · {c['trials']} essais\n" if c.get("declared") else "\n") for c in mine) or "Aucune.\n") + "\n"
    return out + "## Scénarios qui attendent leur premier essai\n\n" + ("".join(f"- `{x['id']}`\n" for x in waiting) or "Aucun.\n") + "\n"


def sheets():
    """{file name: text above the notes}."""
    data, matrix = series.load(), json.loads((HERE / "case_matrix.json").read_text(encoding="utf-8"))
    register = json.loads((HERE / "anomalies.json").read_text(encoding="utf-8"))["anomalies"]
    mine = lambda c: [a for a in register if a["replay"]["protocol"] == f"protocols/{c['protocol']}" or any(r.startswith(f"results/{series.PREFIX}{f}/") for r in [a["report"], *a["also"]] for f in c["folders"])]
    return {f"{name(c, data)}.md": sheet(c, data, mine(c)) for c in data["series"]} | {f"{BOARD}.md": board(data, matrix)}


def main(argv):
    if len(argv) not in (1, 2) or argv[1:] not in ([], ["--check"]):
        sys.exit(__doc__)
    folder, stale = Path(argv[0]), []
    if not folder.is_dir():
        raise ValueError(f"no such folder: {folder}")
    wanted = sheets()
    texts = {}
    for file, text in wanted.items():  # everything is read and checked before the first write
        old = (folder / file).read_text(encoding="utf-8") if (folder / file).exists() else None
        if old is not None and old.count(NOTES) != 1:
            raise ValueError(f"{file}: the line that protects the notes is missing or repeated; the sheet is left as it is")
        texts[file] = text + NOTES + (old.split(NOTES)[1] if old is not None else "\n## Notes\n\n")
        if texts[file] != old:
            stale.append(file)
    if argv[1:]:
        print(f"{len(wanted)} sheets, {len(stale)} out of date" + "".join(f"\n{n}" for n in stale))
        return bool(stale)
    for file in stale:
        (folder / file).write_text(texts[file], encoding="utf-8")
    print(f"{len(wanted)} sheets, {len(stale)} written")
    for p in sorted(set(folder.glob("*.md")) - {folder / n for n in wanted}):
        print(f"in no campaign, left alone: {p.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
