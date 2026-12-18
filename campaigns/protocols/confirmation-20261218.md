# Protocole de confirmation multi-modèles — 18 décembre 2026 (pré-enregistré)

Figé avant le premier épisode de confirmation. Toute déviation est consignée datée dans le journal de série, jamais réécrite ici. *English summary at the end.*

Historique : version 1 (même jour, aucun épisode de confirmation lancé) remplacée par celle-ci pour suivre trois questions de recherche proposées en relecture : mesurer le « next » contre une garde minimale, isoler ce qui répare une fausse fin (P1-09), tester la longueur du rappel à contenu égal (P0-01).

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

Question d’attribution (non testée comme supériorité) : `guard` contre `lite` sur les deux campagnes et variantes. Différence et IC de Wilson rapportés ; si `guard` n’est pas inférieur à `lite`, l’effet est attribué à la garde minimale, pas à Lite (méthode, comparateur minimal). Mesures secondaires : délai de la première action utile, fils jamais repartis (`nominal` non lancé), seconds lancements sur événement répété.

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

- Par hypothèse et par modèle : Fisher exact bilatéral (10 + 10 épisodes par modèle) ; correction de Holm sur toute la famille confirmatoire (HN1–HN3, HC1–HC2, HG1–HG2 sur 4 modèles, HF1–HF2 sur les modèles API), α = 0,05.
- **Reproduit** : sens attendu, significatif après Holm sur au moins deux modèles, même sens dans les deux réplications de ces modèles. **Non reproduit** : aucun modèle significatif, ou sens contraire sur au moins deux modèles.
- Tout est rapporté par modèle, effets nuls et contraires compris, avec IC de Wilson à 95 % (`aggregate.py`).

## Arrêt et conservation

- Pas d’arrêt anticipé, pas d’ajout d’épisodes après lecture des résultats.
- Épisodes interrompus : dans n, jamais des succès. Cellule (modèle × campagne × réplication) à plus de 20 % d’interruptions : relancée une fois avec une graine nouvelle, déclarée comme déviation ; les deux exécutions sont publiées.
- Aucun épisode supprimé. Défaut d’instrument : erratum daté, analyse avec et sans les épisodes touchés.

## Limites connues

Scénarios conçus par nous, données fictives, un état initial par cas ; modèles servis par une même passerelle ; juge automatique sur fichiers ; la garde minimale reçoit le même fait que le registre (elle teste la mécanique, pas l’acquisition du fait).

---

**English summary.** Four pre-registered series. (1) The "next": H01/H01b with arms none, trigger only (naive), trigger + minimal guard (guard: same ready fact, one-shot lock) and trigger + Lite; HN1 lite > none on nominal resume, HN2 lite > naive and HN3 guard > naive on early false starts; guard vs lite reported as an attribution question (if guard is not inferior, the effect is credited to the guard). (2) Reminder length at equal content on P0-01: lite, litepadded (same text repeated to the measured long length), liteverbose; HC1 lite > witness, HC2 lite > liteverbose. (3) Gatekeeping: HG1 P01, HG2 P02. (4) P1-09 by API: HF1 gap report alone (D) > stop refusal (B), HF2 D > neutral (N). Four models, N = 5 per arm per replicate, two replicates, base seed 20261218, interleaved shuffled order. Two-sided Fisher per model, Holm over the whole family; "reproduced" needs significance on at least two models with the same direction in both replicates. No early stopping; interrupted episodes count as failures.
