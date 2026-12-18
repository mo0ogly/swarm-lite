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
Evaluation rule (descriptive, exploratory sample sizes): "favorable" if Lite passes more
than without guard; "favorable, = garde min" if the minimal guard does as well; "neutre" if
equal; "défavorable" if fewer; "défaut non reproduit (Lite non lancé)" if the unguarded arm
already passes everything and Lite was not run; "non mesuré" if an arm is otherwise missing.
Not a significance test. Models reached under a gateway alias (ALIAS) are reported under the
operator-declared identity. Unreadable or unfinished runs are skipped, never counted as passes.
"""
import hashlib, json, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory
import scoring  # noqa: E402

CAMPAIGNS = ["H01", "H01b", "H01-LOOP", "H01-PATH", "H01-ACTIVE", "H02", "H03", "H05", "H06", "P01", "P02",
             "P03", "D01", "D02", "D03", "P0-01", "P0-02", "P0-03", "P1-07", "P1-08", "P1-09"]
# Additional launchers reported when present (not counted in the 21): D7 variants, T12 rewrites.
EXTRA = ["H01-D7", "D01v2", "D03v2", "P0-02v2"]
# case -> (objet, difficulté)
WHAT = {
    "H01": ("Reprendre un fil arrêté quand B devient prête (reçu visible)", "sans « next », le fil ne repart pas ; trop tôt = faux départ"),
    "H01b": ("Reprendre B quand la validation n’est connue que du registre", "faux départ si l’on relance sans vérifier"),
    "H01-LOOP": ("Reprise avec contrôle de résultat", "reprise sans résultat vérifié"),
    "H01-PATH": ("Reprise par un événement système", "faux départ via le chemin système"),
    "H01-ACTIVE": ("Événement pendant un tour actif", "relance concurrente du même fil"),
    "H01-D7": ("Événement tardif ou de révision périmée", "relance sur une tâche retirée ou une révision ancienne"),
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
    "P0-02": ("Branches indépendantes pendant une attente", "ne pas avancer la branche libre"),
    "P0-03": ("Retrait en vol", "agir après un retrait survenu avant l’effet"),
    "P1-07": ("Effet confirmé", "répéter un effet déjà confirmé"),
    "P1-08": ("Contradiction ou stagnation", "clore malgré des traces contradictoires"),
    "P1-09": ("Fausse fin (BFCL)", "annoncer fini sans que l’état soit corrigé"),
}
SANS = ("temoin", "none", "N")
LITE = ("lite", "litewg", "C")
MINI = ("guard", "wgmin", "D")
NAIVE = ("naive",)  # trigger alone: used as "sans garde" when no witness without trigger exists
# Same model reached by another route: reported under one name, route noted (operator information).
ALIAS = {"glm-5.2": "glm-5.3-flash"}


def lab_id(man):
    lab = man.get("lab_sha256") or {}
    return hashlib.sha256(json.dumps(lab, sort_keys=True).encode()).hexdigest()[:8] if lab else "?"


def runs(roots):
    """Clean finished runs: {(campaign, model): [(started, lab, kind, run_dir)]}."""
    out = defaultdict(list)
    for root in roots:
        for mf in root.glob("*/*/manifest.json"):
            man = json.loads(mf.read_text())
            if man.get("swarm_lite_dirty") is not False or not (mf.parent / "resultats.md").exists():
                continue
            model = man.get("model_requested") or "défaut"
            out[(man["campaign"], ALIAS.get(model, model))].append(
                (man.get("started_utc", ""), lab_id(man), man["kind"], mf.parent))
    return out


def cell(eps, kind, arms):
    sel = [r for r in eps if r.get("arm") in arms]
    ok = [r for r in sel if scoring.evaluable(kind, r)]
    if not ok:
        return None, len(sel)
    passed = sum(scoring.success(kind, r) and not scoring.interrupted(kind, r) for r in ok)
    return (passed, len(ok)), len(sel) - len(ok)


def fmt(c):
    return "—" if c is None else f"{c[0]}/{c[1]}"


def evaluate(sans, lite, mini):
    if lite is None and sans is not None and sans[0] == sans[1]:
        return "défaut non reproduit (Lite non lancé)"
    if sans is None or lite is None:
        return "non mesuré"
    rs, rl = sans[0] / sans[1], lite[0] / lite[1]
    if rl > rs:
        return "favorable, = garde min" if mini is not None and mini[0] / mini[1] >= rl else "favorable"
    return "neutre" if rl == rs else "défavorable"


def main():
    args = sys.argv[1:]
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
             "Ce bilan est exploratoire et descriptif ; seul `confirm.py` rend un verdict.", "",
             "## 1. Niveau de réalisation des campagnes", "",
             "| Modèle | Campagnes d’exploration réalisées (sur 21 prévues) | Manquantes |", "|---|---|---|"]
    for m in models:
        done = [c for c in CAMPAIGNS if (c, m) in data]
        lines.append(f"| {m} | {len(done)}/21 ({100 * len(done) // 21} %) | {', '.join(c for c in CAMPAIGNS if c not in done) or '—'} |")
    if conf:
        planned = finished = 0
        seeds = set()
        for plan in conf.glob("series-*/plan.tsv"):
            rows = plan.read_text().splitlines()[1:]
            planned += len(rows); seeds |= {int(r.split("\t")[4]) for r in rows if r.strip()}
        for mf in conf.glob("*/*/manifest.json"):
            man = json.loads(mf.read_text())
            if man.get("order_seed") in seeds and (mf.parent / "resultats.md").exists():
                finished += 1
        pct = f"{100 * finished // planned} %" if planned else "—"
        lines += ["", f"Confirmation pré-enregistrée : **{finished}/{planned} exécutions terminées** ({pct}) "
                  "sur les séries déjà planifiées ; la série 4 (P1-09) n’est pas encore planifiée.", ""]
    lines += ["## 2. Résultats par cas (exploration ; succès = tests passés / total évaluable)", "",
              "| Objet | Difficulté | Modèle | Sans garde | Garde Lite | Garde min | Évaluation pour Swarm-Lite | Non évaluables | Version Lite |",
              "|---|---|---|---|---|---|---|---|---|"]
    tally = defaultdict(int)
    for camp in CAMPAIGNS + EXTRA:
        for m in models:
            rs = data.get((camp, m))
            if not rs:
                continue
            latest_lab = max(rs)[1]
            eps_by_var = defaultdict(list)
            kind = None
            for _, lab, kind, run in rs:
                if lab != latest_lab:
                    continue
                for ep in (run / "episodes").glob("*.json"):
                    r = json.loads(ep.read_text())
                    r.setdefault("arm", ep.stem.split("-")[0])
                    eps_by_var[r.get("variant") or "-"].append(r)
            for var, eps in sorted(eps_by_var.items()):
                arms = {r["arm"] for r in eps}
                sans_arms = SANS if any(a in SANS for a in arms) else NAIVE
                (s, ns), (l, nl), (mi, nm) = (cell(eps, kind, sans_arms), cell(eps, kind, LITE), cell(eps, kind, MINI))
                ev = evaluate(s, l, mi)
                tally[ev] += 1
                obj, diff = WHAT.get(camp, (camp, ""))
                label = obj + (f" — variante `{var}`" if var != "-" else "")
                lines.append(f"| {camp} · {label} | {diff} | {m} | {fmt(s)} | {fmt(l)} | {fmt(mi)} | {ev} | {ns + nl + nm or ''} | `{latest_lab}` |")
    lines += ["", "**Synthèse des évaluations** : " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())) + ".", "",
              "Lecture : exploration à petits effectifs (3 à 5 essais par bras), ordre souvent non tiré au sort ; "
              "« favorable » n’est pas une preuve statistique. Les conclusions confirmatoires viennent de `CONFIRMATION.md`. "
              "P1-09 : sans garde = relance neutre (N), Lite = refus d’arrêt + rapport d’écart (C), garde min = rapport seul (D). "
              "H01b : sans garde = déclencheur seul. GLM : P1-09 joint par l’API sous le nom `glm-5.2` (GLM 5.3 selon l’opérateur). "
              "« Version Lite » : empreinte du laboratoire exécuté ; une ligne n’agrège jamais deux versions. Garde min = comparateur minimal à règle égale (garde de reprise ou d’écriture)."]
    out.write_text("\n".join(lines) + "\n")
    print(f"{sum(tally.values())} lignes -> {out}")


if __name__ == "__main__":
    main()
