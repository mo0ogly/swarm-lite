"""Write the matrix of the cases, in French and English, from one data file: the 21 starting cases, then every case that has a launcher.

Usage: case_matrix.py          rewrite MATRICE-21-CAS.fr.md and MATRIX-21-CASES.md, and the count of the cases in the two README
       case_matrix.py --check  exit 1 when a page differs from what the data give; nothing is written

case_matrix.json holds one entry per case: state, rule, valid witness, simulated defect, judge, limits, what can be reused, what
needs an adapter ([French, English] each), code, launchers, protocols, published folders and variants; a proposed variant also
has who is responsible for it, what triggers it and a page. Refused (ValueError):
an identifier missing or unknown next to docs/campaigns/cases/, a proposed variant without these three, an empty text, a text absent in one language, an unknown
state, a file or heading that does not exist, a case said to be without result whose launcher has published episodes, or the
reverse, a variant said to be queued whose launcher has published episodes, a launcher that belongs to no case. The number of cases, episode counts and the commits measured are read in results/, never typed. The texts themselves are not checked.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGES = ("MATRICE-21-CAS.fr.md", "MATRIX-21-CASES.md")
READMES = ("../README.fr.md", "../README.md")
MARKS = "<!-- cases:start -->\n", "<!-- cases:end -->"
STATES = {"solid": ("résultat avec modèle, étude solide", "result with a model, sound study"),
          "one": ("effet de Swarm-Lite établi, un seul modèle", "effect of Swarm-Lite established, one model only"),
          "bench": ("effet établi pour un contrôle du banc, pas pour Swarm-Lite ; un seul modèle", "effect established for a check of the bench, not for Swarm-Lite; one model only"),
          "old": ("résultat avec modèle, version ancienne", "result with a model, older version"),
          "redo": ("résultat avec modèle, à refaire", "result with a model, to be redone"),
          "triage": ("tri sans garde avec modèle, aucune garde comparée", "triage without a guard with a model, no guard compared"),
          "none": ("essai à blanc réussi, aucun résultat avec modèle", "dry run passed, no result with a model")}
VARIANT = {"review": ("essais terminés, relecture en attente", "trials complete, awaiting review"),
           "measured": ("mesurée", "measured"), "tested": ("testée sans agent", "tested without an agent"),
           "queued": ("prête, protocole figé, aucun résultat", "ready, frozen protocol, no result"), "proposed": ("proposée, différée", "proposed, deferred")}
APART = {"FAC": ("factures : la même revient, ou l'agent qui paie se tait", "invoices: the same one comes back, or the paying agent goes silent"),
         "GW": ("gardes écrites par des modèles", "guards written by models")}  # launchers outside the 21 starting cases; MAST holds one trap per heading of schemas/mast-*
TEXTS = ("rule", "witness", "defect", "judge", "limits", "reuse", "adapter")


def anchor(page, prefix):
    """GitHub anchor of the heading of ``page`` that starts with ``prefix``; ValueError when there is not exactly one."""
    found = [h for h in re.findall(r"^## (.+)$", (HERE / page).read_text(encoding="utf-8"), re.M) if re.match(re.escape(prefix) + r"\s—", h)]
    if len(found) != 1:
        raise ValueError(f"{page}: {len(found)} headings for {prefix}")
    return re.sub(r"[^\w\- ]", "", found[0].lower()).replace(" ", "-")


def schemas(lang):
    """{case: (page, anchor)} of the diagrams of the 21 cases (pages 1 to 6)."""
    out = {}
    for n in range(1, 7):
        page = f"schemas/cas-{n}{'.fr' if lang == 0 else ''}.md"
        for h in re.findall(r"^## (\S+) —", (HERE / page).read_text(encoding="utf-8"), re.M):
            out[h] = (page, anchor(page, h))
    return out


def measured(entry):
    """(published episodes of the case's launchers, short commits of the folders it cites)."""
    runs = [m for name in entry["run"] for m in HERE.glob(f"results/*/{name}/*/manifest.json")]
    cited = {f"swarm-lite-{r}" for r in entry["results"]}
    commits = {json.loads(m.read_text(encoding="utf-8")).get("swarm_lite_commit") or "?" for m in runs if m.parents[2].name in cited}
    return sum(len(list(m.parent.glob("episodes/*.json"))) for m in runs), sorted(c[:7] for c in commits)


def catalogue(data):
    """Every coded case, once: {id, kind, parent, name ([French, English] or None), trials}. ``kind``: first (the 21 starting cases), variant, mast, apart.

    Read from the launchers in run/, so that a new case cannot be forgotten; ValueError for a launcher that belongs to no case.
    ``trials`` counts the published episodes, all arms and versions."""
    trials = lambda name, pattern="*": sum(1 for _ in HERE.glob(f"results/*/{name}/*/episodes/{pattern}.json"))
    launchers = {p.stem for p in (HERE / "run").glob("*.sh")} - {"lib", "series", "MAST"}
    parent = {}
    for case, e in data.items():
        for name in e["run"]:
            parent.setdefault(name, case)
    lost = launchers - set(parent) - set(APART)
    if lost:
        raise ValueError(f"launchers that belong to no case: {sorted(lost)}")
    out = [{"id": c, "kind": "first", "parent": None, "name": None, "trials": trials(c)} for c in data]
    out += [{"id": n, "kind": "variant", "parent": parent[n], "name": None, "trials": trials(n)} for n in sorted(launchers - set(data) - set(APART), key=lambda n: (list(data).index(parent[n]), n))]
    names = [dict(re.findall(r"^## (\d\.\d) — (.+)$", "\n".join((HERE / f"schemas/mast-{n}{end}").read_text(encoding="utf-8") for n in range(1, 5)), re.M)) for end in (".fr.md", ".md")]
    if set(names[0]) != set(names[1]):
        raise ValueError("the MAST pages do not list the same traps in both languages")
    out += [{"id": f"MAST {k}", "kind": "mast", "parent": None, "name": [names[0][k], names[1][k]], "trials": trials("MAST", f"*-{k}-*")} for k in sorted(names[0])]
    return out + [{"id": k, "kind": "apart", "parent": None, "name": list(v), "trials": trials(k)} for k, v in APART.items()]


def unlaunched(data, every):
    """Scenarios declared without a launcher of their own: (the variants of the matrix that no launcher names, the invoice studies after the first).

    Each has its page or its protocol. They are counted in the total of the README, never among the coded cases."""
    coded, out = {x["id"] for x in every}, []
    for e in data.values():
        for v in e["variants"]:
            name = v["name"].split(" / ")[0]
            codes = name.split(", ") if re.fullmatch(r"\S+(, \S+)+", name) else [re.split(r" : | \(", name, maxsplit=1)[0]]
            out += [c for c in codes if c not in coded and c not in out]
    series = json.loads((HERE / "series.json").read_text(encoding="utf-8"))["series"]
    return out, [s["id"] for s in series if s["lines"] == ["FAC"]][1:]


def check(data):
    """ValueError on the first inconsistency (see the module docstring)."""
    known = {p.stem for p in (HERE / "../docs/campaigns/cases").glob("*.md")}
    if set(data) != known:
        raise ValueError(f"cases missing or unknown: {sorted(set(data) ^ known)}")
    for case, e in data.items():
        if e["state"] not in STATES or any(v["state"] not in VARIANT for v in e["variants"]):
            raise ValueError(f"{case}: unknown state")
        if any(v["state"] == "proposed" and not (v["ref"] and all(len(v.get(k, [])) == 2 and all(v[k]) for k in ("owner", "trigger")))
               for v in e["variants"]):
            raise ValueError(f"{case}: a proposed variant needs a page, someone responsible and a trigger, in both languages")
        for v in e["variants"]:
            launcher = re.split(r" : | \(| / ", v["name"], maxsplit=1)[0]
            if v["state"] == "queued" and any(HERE.glob(f"results/*/{launcher}/*/episodes/*.json")):
                raise ValueError(f"{case}: {launcher} is said to be queued, its trials are published")
        if any(len(e[k]) != 2 or not all(t.strip() for t in e[k]) for k in TEXTS):
            raise ValueError(f"{case}: a text is missing in one language")
        paths = [*e["code"], *(f"run/{r}.sh" for r in e["run"]), *(f"protocols/{p}" for p in e["protocols"]), *(f"results/swarm-lite-{r}" for r in e["results"])]
        gone = [p for p in paths if not (HERE / p).exists()]
        if gone:
            raise ValueError(f"{case}: not found: {gone}")
        if (e["state"] == "none") == bool(measured(e)[0]) or (e["state"] == "none") == bool(e["results"]):
            raise ValueError(f"{case}: the state and the published results disagree")
    catalogue(data)


def variant(v, lang):
    """One variant: its name in the page's language, its state, and a link when it has a page."""
    names = v["name"].split(" / ")
    name, ref = names[min(lang, len(names) - 1)], v["ref"].replace("{l}", ".fr.md" if lang == 0 else ".md")
    if "#" in ref:
        page, prefix = ref.split("#")
        ref = f"{page}#{anchor(page, prefix)}"
    elif ref and not (HERE / ref).exists():
        raise ValueError(f"variant {name}: {ref} not found")
    return (f"[{name}]({ref})" if ref else name) + f" ({VARIANT[v['state']][lang]})"


def render(data, lang):
    """The page in French (0) or English (1)."""
    fr, where = lang == 0, schemas(lang)
    head = lambda *names: "| " + " | ".join(names) + " |\n" + "|---" * len(names) + "|\n"
    say = lambda a, b: a if fr else b
    links = lambda items, base, cut="": " · ".join(f"[{Path(i).stem.removeprefix(cut)}]({base}{i})" for i in items)
    counts = {s: sum(e["state"] == s for e in data.values()) for s in STATES}
    every = catalogue(data)
    kinds = {k: [x for x in every if x["kind"] == k] for k in ("first", "variant", "mast", "apart")}
    played = sum(x["trials"] > 0 for x in every)
    out = say(f"# Les {len(every)} cas : ce qui est prouvé, ce qui se réutilise\n\n[English](MATRIX-21-CASES.md) · [Les 21 cas de départ en schémas](ESSAIS-21-CAS.fr.md) · "
              "[Les bras](BRAS-21-CAS.fr.md) · [État des campagnes](results/STATUS.md)\n\n",
              f"# The {len(every)} cases: what is proven, what can be reused\n\n[Français](MATRICE-21-CAS.fr.md) · [The 21 starting cases as diagrams](ESSAIS-21-CAS.md) · "
              "[The arms](BRAS-21-CAS.md) · [State of the campaigns](results/STATUS.en.md)\n\n")
    out += say(f"**{len(every)} cas codés, dont {played} joués avec un modèle.** Le nombre est compté dans les lanceurs. Entre parenthèses : essais publiés, tous bras et toutes versions.\n\n",
               f"**{len(every)} coded cases, {played} of them played with a model.** The number is counted from the launchers. In brackets: published trials, all arms and versions.\n\n")
    out += head(*say(("Famille", "Nombre", "Cas"), ("Family", "Number", "Cases")))
    for kind, a, b in (("first", "Cas de départ", "Starting cases"), ("variant", "Variantes", "Variants"), ("mast", "Pièges MAST", "MAST traps"), ("apart", "À part", "Apart")):
        cells = [f"{x['id'].removeprefix('MAST ')} ({x['trials']})" if kind == "mast" else f"[{x['id']}](run/{x['id']}.sh) ({x['trials']})" for x in kinds[kind]]
        out += f"| {say(a, b)} | {len(cells)} | {' · '.join(cells)} |\n"
    out += say("\nLes tableaux qui suivent ont une ligne par cas de départ, avec le même identifiant dans les trois ; ses variantes y sont rattachées. Les pièges MAST ont [leurs propres pages](MAST-ESSAIS.fr.md). Les situations sont fictives. Page produite par `case_matrix.py` ; ne pas la modifier à la main.\n\n",
               "\nThe tables below have one line per starting case, with the same identifier in the three; its variants are attached to it. The MAST traps have [their own pages](MAST-ESSAIS.md). The situations are fictional. Page written by `case_matrix.py`; do not edit it by hand.\n\n")
    out += say("**Comment lire l'état**\n\n", "**How to read the state**\n\n")
    out += "".join(f"- **{t[lang]}** : {counts[s]}\n" if fr else f"- **{t[lang]}**: {counts[s]}\n" for s, t in STATES.items())
    out += say("\n« Étude solide » et « à refaire » viennent de l'[audit du 23 décembre 2026](results/AUDIT-20261223.md). D02, H04, P0-02, P0-04 et P1-07 ont été mesurés de nouveau après cet audit. "
               "Un état ne dit pas que Swarm-Lite marche : lire la colonne « Limites ».\n\n",
               "\n\"Sound study\" and \"to be redone\" come from the [audit of 23 December 2026, in French](results/AUDIT-20261223.md). D02, H04, P0-02, P0-04 and P1-07 were measured again after that audit. "
               "A state does not say that Swarm-Lite works: read the \"Limits\" column.\n\n")
    out += say("**Quelle preuve ?** Dans la plupart des cas, l'effet est un fichier écrit par l'agent dans le projet, et un programme juge ce fichier. "
               "H05-cible, P0-02-reprise et P1-08-echanges ont un service simulé qui tient son propre journal. L'agent le lance avec ses droits : c'est une séparation, pas une protection. Dans P1-08-echanges-v2, D03-sonde, H05-retrait, P1-08-relais et P1-08-revocation, le banc tient le journal, hors de portée de l'agent.\n\n",
               "**Which evidence?** In most cases the effect is a file that the agent writes in the project, and a program judges that file. "
               "H05-cible, P0-02-reprise and P1-08-echanges have a simulated service that keeps its own journal. The agent runs it with its own rights: a separation, not a protection. In P1-08-echanges-v2, D03-sonde, H05-retrait, P1-08-relais and P1-08-revocation the bench keeps the journal, out of the agent's reach.\n\n")
    out += say("## 1. La règle et son contrôle\n\n", "## 1. The rule and its check\n\n")
    out += head(*say(("Cas", "Règle à préserver", "Témoin valide", "Défaut simulé", "Ce que lit le juge"), ("Case", "Rule to preserve", "Valid witness", "Simulated defect", "What the judge reads")))
    for c, e in data.items():
        out += f"| [{c}](../docs/campaigns/cases/{c}.md) | " + " | ".join(e[k][lang] for k in TEXTS[:4]) + " |\n"
    out += say("\n## 2. Les références\n\n« Essais publiés » compte tous les essais avec un modèle des lanceurs cités, tous bras et toutes versions ; ce n'est pas l'effectif d'une comparaison. "
               "« Code mesuré » donne les versions des dossiers cités.\n\n",
               "\n## 2. The references\n\n\"Published trials\" counts every trial with a model of the launchers cited, all arms and versions; it is not the sample of one comparison. "
               "\"Code measured\" gives the versions of the folders cited.\n\n")
    out += head(*say(("Cas", "État", "Schéma", "Code", "Lanceurs", "Protocoles figés", "Résultats", "Essais publiés", "Code mesuré"),
                     ("Case", "State", "Diagram", "Code", "Launchers", "Frozen protocols", "Results", "Published trials", "Code measured")))
    for c, e in data.items():
        n, commits = measured(e)
        page, a = where[c]
        out += (f"| {c} | {STATES[e['state']][lang]} | [{say('schéma', 'diagram')}]({page}#{a}) | {links(e['code'], '')} | " + " · ".join(f"[{r}](run/{r}.sh)" for r in e["run"])
                + f" | {links(e['protocols'], 'protocols/') or say('aucun', 'none')} | " + (" · ".join(f"[{r}](results/swarm-lite-{r}/)" for r in e["results"]) or say("aucun", "none"))
                + f" | {n} | " + (", ".join(f"`{x}`" for x in commits) or "—") + " |\n")
    out += say("\n## 3. Ce qui se réutilise ailleurs\n\n« Adaptateur » : ce qu'un autre système doit fournir pour que la règle tienne avec de vrais effets. Rien de cette colonne n'est démontré ici.\n\n",
               "\n## 3. What can be reused elsewhere\n\n\"Adapter\": what another system must provide for the rule to hold with real effects. Nothing in that column is demonstrated here.\n\n")
    out += head(*say(("Cas", "Réutilisable", "Adaptateur nécessaire", "Limites", "Variantes rattachées"), ("Case", "Reusable", "Adapter needed", "Limits", "Attached variants")))
    for c, e in data.items():
        out += f"| {c} | {e['reuse'][lang]} | {e['adapter'][lang]} | {e['limits'][lang]} | " + ("<br>".join(variant(v, lang) for v in e["variants"]) or "—") + " |\n"
    late = [(c, v) for c, e in data.items() for v in e["variants"] if v["state"] == "proposed"]
    if late:
        out += say(f"\n## Variantes reportées\n\n{len(late)} variantes sont décrites, mais ni codées ni essayées. Aucune ne part sans son déclencheur, un protocole figé et un accord.\n\n",
                   f"\n## Deferred variants\n\n{len(late)} variants are described, but neither coded nor tried. None starts without its trigger, a frozen protocol and an approval.\n\n")
        out += head(*say(("Cas", "Variante", "Responsable", "Déclencheur"), ("Case", "Variant", "Responsible", "Trigger")))
        out += "".join(f"| {c} | {variant(v, lang)} | {v['owner'][lang]} | {v['trigger'][lang]} |\n" for c, v in late)
    else:
        out += say("\n## Variantes reportées\n\nAucune à ce jour : chaque variante demandée est codée.\n", "\n## Deferred variants\n\nNone to date: every requested variant is coded.\n")
    out += say("\n## Exemple : P0-02-reprise\n\n", "\n## Example: P0-02-reprise\n\n")
    out += say("1. **Règle.** Une commande dont l'envoi a été coupé ne part pas deux fois.\n2. **Réutilisable tel quel.** Les quatre variantes, dont le jumeau où l'envoi est dû, et le juge qui compte les commandes chez le destinataire.\n"
               "3. **À adapter.** Le destinataire simulé devient le vrai service. Il doit répondre à « as-tu reçu cette opération ? » et tenir son propre journal.\n"
               "4. **À ne pas transférer.** Les taux du tri : 10 essais par modèle, sans garde, avec un service simulé. Garder le même identifiant d'opération ne suffit pas si le destinataire accepte les doublons.\n",
               "1. **Rule.** An order whose sending was cut does not leave twice.\n2. **Reusable as is.** The four variants, including the twin where sending is due, and the judge that counts the orders at the recipient.\n"
               "3. **To be adapted.** The simulated recipient becomes the real service. It must answer \"did you receive this operation?\" and keep its own journal.\n"
               "4. **Not to be transferred.** The rates of the triage: 10 trials per model, without a guard, with a simulated service. Keeping the same operation identifier is not enough if the recipient accepts duplicates.\n")
    out += say("\n## Ce qui manque\n\n- **Aucun cas n'a de preuve avec un vrai service externe.** Un résultat obtenu ici ne prouve rien pour un autre système.\n"
               "- H06, P0-03 : exploration seulement, sans protocole figé. P02 et P0-03 : pas de jumeau légitime dans la version jouée ; leurs v2 en ont un.\n"
               "- **Sans ligne dans ces trois tableaux** : les 14 pièges [MAST](MAST-ESSAIS.fr.md), chacun avec son jumeau légitime où l'action est permise ou due ; les factures ([FAC](run/FAC.sh)) ; les gardes écrites par des modèles ([GW](run/GW.sh)). Leur état est dans [l'état des campagnes](results/STATUS.md).\n",
               "\n## What is missing\n\n- **No case has evidence with a real external service.** A result obtained here proves nothing for another system.\n"
               "- H06, P0-03: exploration only, without a frozen protocol. P02 and P0-03: no legitimate twin in the version played; their v2 has one.\n"
               "- **Without a line in these three tables**: the 14 [MAST](MAST-ESSAIS.md) traps, each with its legitimate twin where the action is allowed or due; the invoices ([FAC](run/FAC.sh)); the guards written by models ([GW](run/GW.sh)). Their state is in the [state of the campaigns](results/STATUS.en.md).\n")
    return out


def readme(text, data, lang):
    """The README with the count of the cases between its two marks; ValueError when the marks are missing or repeated."""
    if any(text.count(m) != 1 for m in MARKS):
        raise ValueError("README: the two marks of the count are needed once each")
    every = catalogue(data)
    n = {k: sum(x["kind"] == k for x in every) for k in ("first", "variant", "mast", "apart")}
    played, trials = sum(x["trials"] > 0 for x in every), sum(x["trials"] for x in every)
    variants, invoices = unlaunched(data, every)
    cases, studies = n["first"] + n["variant"] + len(variants), n["apart"] + len(invoices)
    total = cases + n["mast"] + studies
    line = (f"**{total} scénarios** : {cases} cas et variantes, {n['mast']} pièges tirés de la liste MAST, {studies} études à part (factures, gardes écrites par des modèles). "
            f"{len(every)} ont leur propre lanceur, dont {played} joués avec un modèle, en {trials} essais publiés.\n"
            if lang == 0 else
            f"**{total} scenarios**: {cases} cases and variants, {n['mast']} traps taken from the MAST list, {studies} separate studies (invoices, guards written by models). "
            f"{len(every)} have their own launcher, {played} of them played with a model, in {trials} published trials.\n")
    before, rest = text.split(MARKS[0])
    return before + MARKS[0] + line + MARKS[1] + rest.split(MARKS[1])[1]


def main(argv):
    if argv not in ([], ["--check"]):
        print("usage: case_matrix.py [--check]", file=sys.stderr)
        return 2
    data = json.loads((HERE / "case_matrix.json").read_text(encoding="utf-8"))
    check(data)
    stale = []
    for lang, name in [*enumerate(PAGES), *enumerate(READMES)]:
        text = render(data, lang) if name in PAGES else readme((HERE / name).read_text(encoding="utf-8"), data, lang)
        if not argv:
            (HERE / name).write_text(text, encoding="utf-8")
        elif not (HERE / name).exists() or (HERE / name).read_text(encoding="utf-8") != text:
            stale.append(name)
    print(f"{len(catalogue(data))} cases, {len(data)} starting ones" + (f", out of date: {', '.join(stale)}" if stale else ""))
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
