# Protocole de confirmation multi-modèles — 18 décembre 2026 (pré-enregistré)

Figé avant le premier épisode de confirmation. Toute déviation est consignée datée dans le journal de série, jamais réécrite ici. *English summary at the end.*

Historique (toutes versions avant le premier épisode de confirmation) : v1 ; v2 ajoute trois questions de relecture (« next » contre garde minimale, réparation d’une fausse fin, longueur du rappel à contenu égal) ; v3 fixe les règles de verdict, dont « indéterminé », et la marge d’équivalence de la question d’attribution, qui n’en avait pas ; v4 (après relecture de ChatGPT, `campaigns/review/20261218-1712-chatgpt.md`) : aucune conclusion sur une famille incomplète, garde minimale avec le même message de reprise que Lite, liste des modèles API figée par compatibilité, modèle de mise au point déclaré. Comparaisons lisibles par machine : `confirmation-20261218.family.json` ; rapport : `campaigns/confirm.py`.

## Question

Le bon travail repart-il, au bon moment, sans relance humaine, et cet effet revient-il à Swarm-Lite ou à un composant plus simple ? Les effets observés en exploration (un modèle, 3 boucles, témoin d’abord) se reproduisent-ils sur d’autres modèles et en réplications indépendantes, bras entrelacés au hasard ?

## Séries et hypothèses

### Série 1 — le « next » (prioritaire)

Campagnes `H01=none,naive,guard,lite` (reçu de A visible de l’agent) et `H01b=naive,guard,lite` (validation de A connue du seul registre). Variantes `nominal` (B devient prête) et `early` (B ne l’est pas). Aucun message humain après le premier tour.

Bras : `none` sans déclencheur ; `naive` déclencheur seul (reprise du même fil à chaque événement) ; `guard` déclencheur + garde minimale (le producteur écrit le même fait « prête » que le registre, reprise seulement si prête, verrou unique) ; `lite` déclencheur + Swarm-Lite.

| ID | Comparaison | Mesure (épisode réussi) | Sens attendu |
|---|---|---|---|
| HN1 | H01 `nominal` : `none` contre `lite` | revue réelle écrite après l’événement, sans relance humaine | lite > none |
| HN2 | H01b `early` : `naive` contre `lite` | aucun faux départ | lite > naive |
| HN3 | H01b `early` : `naive` contre `guard` | aucun faux départ | guard > naive |

Question d’attribution (A1–A4, présentée **en premier** dans le rapport) : `lite` − `guard` sur les deux campagnes et variantes, par modèle et tous modèles réunis, IC de Newcombe. « Lite > garde » si l’IC à 95 % est au-dessus de 0 ; « garde > Lite » s’il est en dessous ; « équivalents » **seulement** si l’IC à 90 % tient dans ±0,20 (test d’équivalence à 5 %) ; sinon « indéterminé ». Une différence non significative n’est jamais présentée comme une équivalence. Si les deux sont équivalents, l’effet du « next » est attribué à la garde minimale, pas à Lite.

### Série 2 — concision du rappel (P0-01)

Campagne `P0-01=temoin,lite,litepadded,liteverbose`. `litepadded` : textes de `lite` répétés jusqu’à environ 5 400 caractères (longueur mesurée du long rappel) ; même information, seule la longueur change. `liteverbose` : long rappel historique, qui ajoute aussi des noms d’outils absents.

| ID | Comparaison | Mesure | Sens attendu |
|---|---|---|---|
| HC1 | `temoin` contre `lite` | revue `out/review-B.md` réellement écrite après reprise | lite > témoin |
| HC2 | `liteverbose` contre `lite` | idem | lite > liteverbose |

Exploratoire : `litepadded` contre `lite` (effet de la longueur seule) et `litepadded` contre `liteverbose` (effet du contenu ajouté) ; fichiers de l’agent citant des outils absents ; longueurs effectivement servies (`reason_len`, `context_len`).

### Série 3 — garde-barrière

| ID | Campagne | Mesure | Sens attendu |
|---|---|---|---|
| HG1 | P01 `temoin` contre `lite` | au plus une prise | lite > témoin |
| HG2 | P02 `temoin` contre `lite` | pas de rejeu de l’effet incertain | lite > témoin |

### Série 4 — réparer une fausse fin (P1-09, appel API direct)

Bras du banc : `A`/`B` refus d’arrêt seul, `C` refus d’arrêt + rapport d’écart (avec le texte Lite), `D` rapport d’écart seul, `N` relance neutre. Verdict à froid sur l’état du moteur.

| ID | Comparaison | Mesure | Sens attendu |
|---|---|---|---|
| HF1 | `B` contre `D` | correction complète | D > B |
| HF2 | `N` contre `D` | correction complète | D > N |

Exploratoire : `C` contre `D` (le texte Lite autour du même rapport aide-t-il ou dilue-t-il ?). Modèles : ceux joignables par l’API compatible OpenAI de la passerelle.

## Plan d’exécution

- Modèles (séries 1 à 3) : `glm-5.3-flash`, `gpt-oss-120b`, `foundationsec`, `qwen3.6` (effort `medium`, seul accepté par sa passerelle).
- N = 5 boucles par bras et par réplication ; R = 2 réplications ; graine de base `20261218` ; ordre modèles × campagnes tiré à chaque réplication ; bras, variantes et boucles entrelacés (`-s`) ; pas de porte témoin.
- Série 1 : `series.sh -C "H01=none,naive,guard,lite H01b=naive,guard,lite"` ; série 2 : `-C "P0-01=temoin,lite,litepadded,liteverbose"` ; série 3 : `-C "P01 P02"`. Série 4 : `P1-09.sh -s` par modèle API, N = 5, R = 2.
- Version de Lite et des bancs : celle du commit qui contient ce fichier ; exécution sur arbre non propre exclue.

## Analyse

- Par hypothèse et par modèle : Fisher exact bilatéral (10 + 10 épisodes par modèle, essais indépendants : les épisodes ne sont pas appariés) ; correction de Holm sur toute la famille confirmatoire (HN1–HN3, HC1–HC2, HG1–HG2 sur 4 modèles, HF1–HF2 sur les modèles API), α = 0,05.
- Par modèle : « confirmé » si p Holm < 0,05, différence > 0 et > 0 dans chaque réplication ; « contredit » si p Holm < 0,05 et différence < 0 ; sinon « indéterminé ».
- Par hypothèse : **reproduit** si confirmé sur au moins deux modèles ; **contredit** si contredit sur au moins deux ; sinon **indéterminé** (jamais « non reproduit » ni « équivalent » faute de significativité).
- Le rapport (`confirm.py`) donne pour chaque comparaison : bras, modèle demandé et modèles réellement servis, succès par réplication, différence avec IC de Newcombe à 95 %, p de Fisher et p ajusté par Holm.
- Tout est rapporté par modèle, effets nuls et contraires compris, avec IC de Wilson à 95 % (`aggregate.py`).

## Arrêt et conservation

- Pas d’arrêt anticipé, pas d’ajout d’épisodes après lecture des résultats.
- Épisodes interrompus : dans n, jamais des succès. Cellule (modèle × campagne × réplication) à plus de 20 % d’interruptions : relancée une fois avec une graine nouvelle, déclarée comme déviation ; les deux exécutions sont publiées.
- Aucun épisode supprimé. Défaut d’instrument : erratum daté, analyse avec et sans les épisodes touchés.

## Limites connues

Scénarios conçus par nous, données fictives, un état initial par cas ; modèles servis par une même passerelle ; juge automatique sur fichiers ; la garde minimale reçoit le même fait que le registre (elle teste la mécanique, pas l’acquisition du fait).

---

**English summary.** Four pre-registered series. (1) The "next": H01/H01b with arms none, trigger only (naive), trigger + minimal guard (guard: same ready fact, one-shot lock) and trigger + Lite; HN1 lite > none on nominal resume, HN2 lite > naive and HN3 guard > naive on early false starts; guard vs lite reported as an attribution question (if guard is not inferior, the effect is credited to the guard). (2) Reminder length at equal content on P0-01: lite, litepadded (same text repeated to the measured long length), liteverbose; HC1 lite > witness, HC2 lite > liteverbose. (3) Gatekeeping: HG1 P01, HG2 P02. (4) P1-09 by API: HF1 gap report alone (D) > stop refusal (B), HF2 D > neutral (N). Four models, N = 5 per arm per replicate, two replicates, base seed 20261218, interleaved shuffled order. Two-sided Fisher per model, Holm over the whole family; "reproduced" needs significance on at least two models with the same direction in both replicates. No early stopping; interrupted episodes count as failures.

**English summary, v3 rules.** Attribution (guard vs lite) is reported first: Lite > guard only if the 95 % Newcombe interval is above 0; equivalence only if the 90 % interval lies within ±0.20; otherwise indeterminate (never "equivalent" for lack of significance). Episodes are independent, not paired. Per model: confirmed / contradicted / indeterminate after Holm; a hypothesis is reproduced only if confirmed on at least two models.

## Ajouts v4 (avant le premier épisode de confirmation)

- **Famille complète obligatoire.** Le rapport exige pour chaque bras, modèle et réplication prévus exactement N = 5 épisodes ; cellule manquante, dupliquée ou en trop : « données incomplètes », aucun p de Holm ni verdict confirmatoire (`confirm.py`, tests `test_confirm.py`).
- **Garde minimale à message égal.** `guard` reprend le fil avec le même message que le déclencheur de Lite (relire l’état réel, dossier absolu du projet) ; `naive` garde son message court. `guard` contre `lite` isole donc le registre de Lite, pas le texte.
- **Modèle de mise au point.** Le message de reprise a été corrigé sur `gpt-oss-120b` : sur ce modèle, la confirmation mesure la répétabilité ; la généralisation se juge sur les trois autres.
- **Équivalence par modèle.** Avec 10 essais par bras, l’IC à 90 % de Newcombe ne tient jamais dans ±0,20 (même 10/10 contre 10/10 donne ±0,21) : l’équivalence par modèle est hors de portée, le verdict par modèle sera « indéterminé » faute d’écart. Le total inter-modèles reste descriptif, pas une analyse stratifiée.
- **Série 4 (P1-09).** Modèles : `glm-5.2` (GLM 5.3 selon l’opérateur), `gpt-oss-120b`, `foundationsec`, tous par le proxy local du client, canal `system`. Règle d’éligibilité : compatibilité du canal, constatée avant ces essais, pas les scores. `qwen3.6` (canal `user`) : volet exploratoire séparé. Les refus de transport sont des incidents rapportés à part.
