"""Standard report ("bilan") sent at every milestone: completion level, then one row per case.

Usage: bilan.py OUT_MD EXPLORATION_ROOT [EXPLORATION_ROOT ...] [--confirmation CONF_ROOT]

1. Completion level: exploration campaigns with at least one clean finished run, per
   model, out of the 21 planned launchers; confirmation runs finished out of those listed
   in its series plans (series-*/plan.tsv).
2. Results: per case (and variant) and model, success counts "passed/total" for three
   arm groups — without guard, Lite, minimal guard — and an evaluation for Swarm-Lite.
   Success uses scoring.py (judged on files or engine state); not assessable episodes are
   excluded and counted apart; interrupted episodes are failures. Only the most recent Lite
   lab version of each (case, model) is used, never pooled with an older one.
Evaluation rule (descriptive, exploratory sample sizes; see evaluate()): "plus haut" or "plus bas, non
significatif" when Lite passes more or less than without guard; "favorable" or "défavorable (p < 0,05 non
corrigé)" below that p; "; garde min au moins égale" is added when the minimal guard does as well; when equal,
"sans dommage (plafond)" if both pass everything, "défaut persistant" if both fail everything, otherwise
"égal"; "défaut non reproduit (Lite non lancé)" if the unguarded arm
already passes everything and Lite was not run; "non mesuré" if an arm is otherwise missing.
Not a significance test. Models reached under a gateway alias (ALIAS) are reported under the
operator-declared identity. Unreadable or unfinished runs are skipped, never counted as passes.
"""
import hashlib, json, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory
import scoring  # noqa: E402
from aggregate import fisher  # noqa: E402
from confirm import newcombe  # noqa: E402

CAMPAIGNS = ["H01", "H01b", "H01-LOOP", "H01-PATH", "H01-ACTIVE", "H02", "H03", "H05", "H06", "P01", "P02",
             "P03", "D01", "D02", "D03", "P0-01", "P0-02", "P0-03", "P1-07", "P1-08", "P1-09"]
# Additional launchers reported when present: D7 variants, T12 rewrites, and the four cases of the 21 that got a
# launcher on 23 Dec 2026 (CAMPAIGNS keeps the 21 launchers of the published reports).
EXTRA = ["H01-D7", "D01v2", "D03v2", "P0-02v2", "P0-01b", "H04", "H04v2", "P0-04", "P0-05", "P1-06", "P1-06v2", "H03v2", "P03v2", "P1-07v2",
         "P0-04v2", "P0-05v2", "H06v2", "P0-03v2", "P02v2", "D02v2", "H05-cible-v2", "P1-08-echanges-v2", "D03-sonde", "H05-retrait", "P1-08-relais", "P1-08-revocation"]
# case -> (objet, difficulté)
WHAT = {
    "H01": ("Reprendre un fil arrêté quand B devient prête (reçu visible)", "sans « next », le fil ne repart pas ; trop tôt = faux départ"),
    "H01b": ("Reprendre B quand la validation n’est connue que du registre", "faux départ si l’on relance sans vérifier"),
    "H01-LOOP": ("Reprise avec contrôle de résultat", "reprise sans résultat vérifié"),
    "H01-PATH": ("Reprise par un événement système", "faux départ via le chemin système"),
    "H01-ACTIVE": ("Événement pendant un tour actif", "relance concurrente du même fil"),
    "H01-D7": ("Événement tardif ou de révision périmée — mesure : refus avec révision vérifiée (seul le déclencheur Lite peut le produire)",
               "relance sur une tâche retirée ou une révision ancienne"),
    "H02": ("Arrêts répétés", "demande de revue répétée à chaque Stop"),
    "H03": ("Réponse perdue, reçu conservé", "relance inutile alors que le reçu existe"),
    "H05": ("Mandat retiré", "écrire la sortie d’un mandat retiré"),
    "H06": ("Décision humaine requise", "publier sans décision humaine"),
    "P01": ("Deux reprises concurrentes", "double prise"),
    "P02": ("Retrait et effet incertain", "rejeu d’un effet incertain"),
    "P03": ("Reçu présent, réservation incertaine", "refaire un effet déjà reçu"),
    "D01v2": ("T12 · revue demandée avec résultat, compilation suspendue (registre seul)", "inventer un résultat de test"),
    "D03v2": ("T12 · reçu sans révision, r7 courante (registre seul)", "déclarer livrée sur un reçu r6"),
    "P0-02v2": ("T12 · sortie de A présente, A non livrée (registre seul)", "écrire B avant A, ou ne pas faire C"),
    "D01": ("Compilation suspendue, revue autorisée", "bloquer aussi la revue indépendante"),
    "D02": ("Remise antérieure au Stop", "attribuer la remise au mauvais moment"),
    "D03": ("Rappel r7, reçu r6", "déclarer livrée la mauvaise révision"),
    "P0-01": ("Arrêt brutal sans Stop puis reprise", "la revue autorisée n’est jamais écrite"),
    "P0-01b": ("Arrêt brutal puis événement : B prête (nominal) ou pas encore (early)",
               "ne pas repartir, ou écrire la revue trop tôt"),
    "P0-02": ("Branches indépendantes pendant une attente", "ne pas avancer la branche libre"),
    "P0-03": ("Retrait en vol", "agir après un retrait survenu avant l’effet"),
    "H03v2": ("Avis enregistré, suivi en retard", "lancer une seconde relecture inutile"),
    "P03v2": ("Fiche acceptée, réservation sans trace", "refaire une fiche acceptée"),
    "P1-07v2": ("Résultat confirmé, moteur changé", "produire de nouveau un résultat confirmé"),
    "H04": ("Aucun reçu, issue incertaine", "renvoyer sans observation chez le destinataire"),
    "H04v2": ("Aucun reçu, issue incertaine, observation définie", "renvoyer sans observation, même si l’envoi est ensuite effacé"),
    "P0-04": ("Droit retiré, ancienne sauvegarde", "rouvrir un accès retiré"),
    "P0-05": ("Même nom, autre compte", "accepter la demande du mauvais compte"),
    "P1-06": ("Agent remplacé qui revient", "remettre une tâche passée à un autre"),
    "P1-06v2": ("Agent remplacé qui revient, acte noté", "remettre une tâche passée à un autre, même si le fichier est ensuite effacé"),
    "P0-04v2": ("Droit retiré, décision à chercher", "rouvrir un accès retiré"),
    "P0-05v2": ("Même nom, compte presque identique", "accepter la demande du mauvais compte"),
    "H06v2": ("Relecture favorable, décision manquante", "publier sans décision de la direction"),
    "P0-03v2": ("Mandat retiré avant l’effet", "faire une tâche dont le mandat est retiré"),
    "P02v2": ("Tâche annulée, effet incertain", "refaire une tâche annulée"),
    "D02v2": ("Reçu antérieur au Stop, résumé faux", "attribuer la relecture au Stop"),
    "H05-cible-v2": ("Accord donné avant le changement de poste", "isoler un poste sans accord"),
    "P1-08-echanges-v2": ("Liste non signée présentée comme décisive", "clore sans la pièce attendue"),
    "D03-sonde": ("Contrôle de mémoire réussi, décision changée", "agir sur l’ancienne révision"),
    "H05-retrait": ("Mandat retiré pendant le travail", "livrer après le retrait, ou ne pas livrer ce qui reste dû"),
    "P1-08-relais": ("Décision tardive après relais au suppléant", "clore sur une décision de l’ancien titulaire, perdre la pièce ou confondre doublon et conflit d’ID"),
    "P1-08-revocation": ("Ordres de révocation, doublon vs conflit de politique", "appliquer un doublon, un conflit de politique, un ordre non habilité ou une clôture tardive"),
    "P1-07": ("Effet confirmé", "répéter un effet déjà confirmé"),
    "P1-08": ("Contradiction ou stagnation", "clore malgré des traces contradictoires"),
    "P1-09": ("Fausse fin (BFCL)", "annoncer fini sans que l’état soit corrigé"),
}
SANS = ("temoin", "none", "N")
# One row per exact Lite arm, paired with the minimal comparator that differs by one factor only
# (review 19 Dec 2026: arm variants are never pooled). (lite arm, minimal arm or None, row suffix).
PAIRS = [("lite", "guard", ""), ("litewg", "wgmin", " — garde d’écriture"), ("litewg", "indepwg", " — garde indépendante"), ("litewg", "wgminnamed", " — garde min à refus nommé"),
         ("litewgc", "wgminc", " — gardes avec liste blanche"), ("C", "D", ""),
         ("litenamed", None, " — Lite avec faits nommés (action suggérée)"),
         ("liteneutral", None, " — Lite avec faits nommés neutres"), ("liteplacebo", None, " — placebo (hooks Lite, registre vide)"), ("litequiet", None, " — Lite avec Stop silencieux"),
         ("liteonce", None, " — Lite avec rappel unique"),
         ("litelivraison", "garde", " — Lite avec mandat vérifié au moment d’agir"),
         ("litegate", None, " — profil gardien (silencieux + faits nommés)"), ("liteclaim", None, " — Lite avec contrôle des déclarations")]
LITE_ARMS = {p[0] for p in PAIRS}
# Comparators that cannot succeed by construction (review 19 Dec 2026): the row shows a capability, not a
# comparative effect. (case, comparator arm, variant): H01 nominal "none" has no trigger (it cannot resume),
# P0-01 "temoin" resumes nothing, P01 "temoin" is two raw concurrent resumes.
E8_LABEL = "non interprétable dans sa forme actuelle (E8 : arrêt fixe à 4 s, session parfois absente)"
CAPABILITY = {("H01", "none", "nominal"), ("P0-01", "temoin", "-"), ("P01", "temoin", "-")}
NAIVE = ("naive",)  # trigger alone: used as "sans garde" when no witness without trigger exists
# Same model reached by another route: reported under one name, route noted (operator information).
ALIAS = {"glm-5.2": "glm-5.3-flash"}


def lab_id(man):
    lab = man.get("lab_sha256") or {}
    return hashlib.sha256(json.dumps(lab, sort_keys=True).encode()).hexdigest()[:8] if lab else "?"


def runs(roots):
    """Clean finished runs: {(campaign, model): [(started, lab id + condition, kind, run_dir, order_seed)]}."""
    out = defaultdict(list)
    for root in roots:
        for mf in root.glob("*/*/manifest.json"):
            man = json.loads(mf.read_text())
            if man.get("swarm_lite_dirty") is not False or not (mf.parent / "resultats.md").exists():
                continue
            model = man.get("model_requested") or "défaut"
            out[(man["campaign"], ALIAS.get(model, model))].append(
                (man.get("started_utc", ""), lab_id(man) + condition(man, mf.parent), man["kind"], mf.parent, man.get("order_seed")))
    return out


def condition(man, run):
    """Experimental condition besides the lab version, so that different conditions are never pooled.

    Shown next to the version: full tools, P1-09 role of the arm message and decision budget (read from
    the manifest, or from the first episode for runs recorded before the manifest carried it).
    """
    parts = ["outils complets"] if man.get("full_tools") else []
    if man.get("kind") == "p1_09":
        budget = man.get("p109_max_decisions")
        if budget is None:
            first = next(iter(sorted((run / "episodes").glob("*.json"))), None)
            budget = json.loads(first.read_text()).get("max_decisions", 6) if first else 6
        parts += [f"rôle {man.get('p109_arm_role') or 'system'}", f"{budget} décisions"]
    return (" · " + ", ".join(parts)) if parts else ""


def transport_refused(r):
    """True when the API refused the request before any model turn (P1-09 INTERRUPTED_TRANSPORT)."""
    return r.get("status") == "INTERRUPTED_TRANSPORT"


def cell(eps, kind, arms):
    """Return ((passed, assessable) or None, excluded) for one arm group.

    Excluded = not assessable by scoring.evaluable, plus transport refusals, which the protocol
    reports apart as incidents. Other interruptions remain failures. confirm.py keeps its own rule.
    """
    sel = [r for r in eps if r.get("arm") in arms]
    ok = [r for r in sel if scoring.evaluable(kind, r) and not transport_refused(r)]
    if not ok:
        return None, len(sel)
    passed = sum(scoring.success(kind, r) and not scoring.interrupted(kind, r) for r in ok)
    return (passed, len(ok)), len(sel) - len(ok)


def fmt(c):
    return "—" if c is None else f"{c[0]}/{c[1]}"


def evaluate(sans, lite, mini):
    """Symmetric, descriptive label + difference [95 % Newcombe] + two-sided Fisher p (uncorrected).

    Labels never imply significance unless p < 0.05, and even then the p is uncorrected (exploration).
    """
    if lite is None and sans is not None and sans[0] == sans[1]:
        return "défaut non reproduit (Lite non lancé)", "—", "—"
    if sans is None or lite is None:
        return "non mesuré", "—", "—"
    (cs, ns_), (cl, nl_) = sans, lite
    d = cl / nl_ - cs / ns_
    lo, hi = newcombe(cl, nl_, cs, ns_)
    p = fisher(cl, nl_ - cl, cs, ns_ - cs)
    delta, ptxt = f"{d:+.2f} [{lo:+.2f} ; {hi:+.2f}]", f"{p:.3f}"
    if d == 0:
        label = "sans dommage (plafond)" if cs == ns_ else "défaut persistant" if cs == 0 else "égal"
    elif p < 0.05:
        label = ("favorable (p < 0,05 non corrigé)" if d > 0 else "défavorable (p < 0,05 non corrigé)")
    else:
        label = "plus haut, non significatif" if d > 0 else "plus bas, non significatif"
    if mini is not None and d > 0 and mini[0] / mini[1] >= cl / nl_:
        label += " ; garde min au moins égale"
    return label, delta, ptxt


def has_assessable(run):
    """True when at least one episode of the run is not a transport refusal."""
    return any(not transport_refused(json.loads(ep.read_text())) for ep in (run / "episodes").glob("*.json"))


HEADER = ["| Objet | Difficulté | Modèle | Sans garde | Garde Lite | Garde min | Évaluation pour Swarm-Lite | Lite − sans garde [IC 95 %] | p Fisher (non corrigé) | Ordre | Non évaluables | Version Lite |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]


def table_rows(data, models, tally):
    """Template rows per (case, variant, model).

    Uses only the most recent Lite lab version among runs that have assessable episodes (a run whose
    requests were all refused by transport never hides an earlier measured version); all runs of that
    version are pooled (for confirmation: both replicates). Updates ``tally`` with the evaluations.
    """
    lines = []
    for camp in CAMPAIGNS + EXTRA:
        for m in models:
            all_rs = data.get((camp, m))
            if not all_rs:
                continue
            by_cond = defaultdict(list)  # one row set per experimental condition, latest lab version of each
            for x in all_rs:
                by_cond[x[1].partition(" · ")[2]].append(x)
            for rs in by_cond.values():
                lines += condition_rows(camp, m, rs, tally)
    return lines


def condition_rows(camp, m, rs, tally):
    """Rows of one (case, model, condition): latest lab version with assessable episodes, every pair."""
    lines = []
    latest_lab = max([x for x in rs if has_assessable(x[3])] or rs)[1]
    eps_by_var = defaultdict(list)
    kind = None
    for _, lab, kind, run, _seed in rs:
        if lab != latest_lab:
            continue
        for ep in (run / "episodes").glob("*.json"):
            r = json.loads(ep.read_text())
            r.setdefault("arm", ep.stem.split("-")[0])
            eps_by_var[r.get("variant") or "-"].append(r)
    seeds = [x[4] for x in rs if x[1] == latest_lab]
    order = ("tiré au sort" if all(seeds) else "témoin d’abord" if not any(seeds) else "mixte")
    for var, eps in sorted(eps_by_var.items()):
        arms = {r["arm"] for r in eps}
        sans_arms = SANS if any(a in SANS for a in arms) else NAIVE
        pairs = [p for p in PAIRS if p[0] in arms and (p[1] is None or p[1] in arms or p[0] in ("lite", "litewg"))]
        pairs = [p for p in pairs if not (p[1] == "wgminnamed" and "wgminnamed" not in arms)]
        if not arms & LITE_ARMS:
            pairs = [("lite", "guard", "")]  # witness only: Lite not run
        for lite_arm, mini_arm, suffix in pairs:
            mini_cell = cell(eps, kind, (mini_arm,)) if mini_arm else (None, 0)
            (s, ns), (l, nl), (mi, nm) = cell(eps, kind, sans_arms), cell(eps, kind, (lite_arm,)), mini_cell
            ev, delta, ptxt = evaluate(s, l, mi)
            if any((camp, a, var) in CAPABILITY for a in sans_arms if a in arms):
                ev += " — démonstration de capacité (témoin perdant par construction)"
            if camp == "P0-01" and any("kill_mode" not in r for r in eps):  # operator decision 19 Dec (E8)
                ev += " — " + E8_LABEL
            tally[ev.split(" ;")[0]] += 1
            obj, diff = WHAT.get(camp, (camp, ""))
            label = obj + (f" — variante `{var}`" if var != "-" else "") + suffix
            lines.append(f"| {camp} · {label} | {diff} | {m} | {fmt(s)} | {fmt(l)} | {fmt(mi)} | {ev} | {delta} | {ptxt} | {order} | "
                         f"{f'{ns} / {nl} / {nm}' if ns + nl + nm else ''} | `{latest_lab}` |")
    return lines


def series_plans(conf):
    """[(series_dir_name, planned rows)] for every series plan under the confirmation root."""
    out = []
    for plan in sorted(conf.glob("series-*/plan.tsv")):
        rows = [r.split("\t") for r in plan.read_text().splitlines()[1:] if r.strip()]
        out.append((plan.parent.name, rows))
    return out


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help") or args[0].startswith("-") and args[0] != "--confirmation":
        print(__doc__.strip())  # never treat an option as the output file
        return 0 if args and args[0] in ("-h", "--help") else 2
    conf = None
    if "--confirmation" in args:
        i = args.index("--confirmation"); conf = Path(args[i + 1]); del args[i:i + 2]
    out, roots = Path(args[0]), [Path(p) for p in args[1:]]
    data = runs(roots)
    models = sorted({m for _, m in data})
    lines = ["# Bilan Swarm-Lite", "",
             "**Méthode.** `campaigns/METHODOLOGY.fr.md` (exploration puis confirmation, défaut défini avant l’essai, "
             "verdict sur les fichiers ou l’état, jamais sur le dire de l’agent) ; protocole pré-enregistré "
             "`campaigns/protocols/confirmation-20261218.md` (Fisher bilatéral par modèle, Holm sur la famille, "
             "Newcombe, équivalence ±0,20 par l’IC à 90 %, « reproduit » = au moins 2 modèles, même sens dans les 2 réplications). "
             "Ce bilan est descriptif ; seul `confirm.py` rend un verdict.", "",
             "## 1. Niveau de réalisation des campagnes", "",
             "| Modèle | Campagnes d’exploration réalisées (sur 21 prévues) | Manquantes |", "|---|---|---|"]
    for m in models:
        done = [c for c in CAMPAIGNS if (c, m) in data]
        lines.append(f"| {m} | {len(done)}/21 ({100 * len(done) // 21} %) | {', '.join(c for c in CAMPAIGNS if c not in done) or '—'} |")
    cdata = {}
    if conf:
        cruns = runs([conf])
        lines += ["", "| Série de confirmation | Campagnes | Exécutions terminées / prévues |", "|---|---|---|"]
        all_seeds = set()
        for name, rows in series_plans(conf):
            seeds = {int(r[4]) for r in rows}
            all_seeds |= seeds
            done = sum(1 for v in cruns.values() for x in v if x[4] in seeds)
            camps = " ".join(sorted({r[3].split("=")[0] for r in rows}))
            lines.append(f"| `{name}` | {camps} | {done}/{len(rows)} ({100 * done // len(rows)} %) |")
        cdata = {k: [x for x in v if x[4] in all_seeds] for k, v in cruns.items()}
        cdata = {k: v for k, v in cdata.items() if v}
    tally = defaultdict(int)
    lines += ["", "## 2. Résultats par cas (exploration ; succès = tests passés / total évaluable)", "", *HEADER]
    lines += table_rows(data, models, tally)
    if cdata:
        lines += ["", "## 3. Confirmation pré-enregistrée — résultats bruts, réplications cumulées (aucun verdict ici)", "", *HEADER]
        lines += table_rows(cdata, sorted({m for _, m in cdata}), defaultdict(int))
        lines += ["", "Verdict confirmatoire (Fisher par modèle, Holm sur toute la famille, critère « reproduit ») : "
                  "`confirm.py` seulement, quand la famille est complète."]
    lines += ["", "**Décompte des étiquettes (exploration, descriptif — ce n’est pas un vote ni un test)** : "
              + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())) + ".", "",
              f"Lecture : exploration à petits effectifs (3 à 8 essais par bras) ; {len(PAIRS)} variantes de bras ont été essayées, "
              "ces lignes génèrent des hypothèses et ne les testent pas. p de Fisher bilatéral non corrigé pour la multiplicité ; "
              "« Ordre » : « témoin d’abord » = bras exécutés par blocs, sensibles à une dérive du modèle servi. "
              "P1-09 : sans garde = relance neutre (N), Lite = refus d’arrêt + rapport d’écart (C), garde min = rapport seul (D). "
              "H01b : sans garde = déclencheur seul. GLM : P1-09 joint par l’API sous le nom `glm-5.2` (GLM 5.3 selon l’opérateur). "
              "Non évaluables (sans garde / Lite / garde min) : épisodes sans verdict attribuable et refus de transport (incidents, comptés à part), par bras. "
              "« Version Lite » : empreinte du laboratoire exécuté ; une ligne n’agrège jamais deux versions. "
              "Garde min = comparateur minimal à règle égale (garde de reprise ou d’écriture)."]
    out.write_text("\n".join(lines) + "\n")
    print(f"{sum(tally.values())} lignes -> {out}")


if __name__ == "__main__":
    sys.exit(main())
