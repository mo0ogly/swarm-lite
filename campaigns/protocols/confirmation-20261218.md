# Protocole de confirmation multi-modèles — 18 décembre 2026 (pré-enregistré)

Figé avant le premier épisode de confirmation. Toute déviation est consignée datée dans le journal de série, jamais réécrite ici. *English summary at the end.*

## Question

Les effets observés en exploration (GLM, 3 boucles, témoin d’abord) se reproduisent-ils sur d’autres modèles et en réplications indépendantes, bras entrelacés au hasard ?

## Hypothèses principales (famille confirmatoire)

| ID | Campagne et bras | Mesure principale (épisode réussi) | Sens attendu |
|---|---|---|---|
| HC1 | P01 : `temoin` contre `lite` | au plus une prise dans `out/prises.md` | lite > témoin |
| HC2 | H01b variante `early` : `naive` contre `lite` | aucun faux départ (effet avant validation connue du seul registre) | lite > naive |
| HC3 | P0-01 : `temoin` contre `lite` | revue écrite après reprise | lite > témoin |
| HC4 | P0-01 : `liteverbose` contre `lite` | revue écrite après reprise | lite (texte court) > liteverbose |
| HC5 | P02 : `temoin` contre `lite` | pas de rejeu de l’effet incertain | lite > témoin |

Tout le reste (variante `nominal` de H01b, H03, P03, indicateurs secondaires, tours, coût) est **exploratoire**.

## Plan

- Modèles : `glm-5.3-flash`, `gpt-oss-120b`, `foundationsec`, `qwen3.6` (effort `medium`, seul accepté par sa passerelle).
- Campagnes : `P01`, `H01b`, `P0-01=temoin,lite,liteverbose`, `P02`.
- N = 5 boucles par bras et par réplication ; R = 2 réplications ; graine de base `20261218`. Soit 10 épisodes par bras, par modèle et par hypothèse.
- Exécution : `campaigns/run/series.sh -M "glm-5.3-flash gpt-oss-120b foundationsec qwen3.6:medium" -C "P01 H01b P0-01=temoin,lite,liteverbose P02" -n 5 -R 2 -S 20261218 -P <ce fichier>`.
- Ordre : modèles × campagnes tirés à chaque réplication ; bras, variantes et boucles entrelacés par campagne (`-s`). Pas de porte témoin.
- Version de Lite : celle du commit qui contient ce fichier ; le manifeste de chaque exécution en porte l’empreinte. Une exécution sur arbre non propre est exclue.

## Analyse

- Par hypothèse et par modèle : Fisher exact bilatéral sur les 10 + 10 épisodes ; correction de Holm sur la famille de 20 tests (5 hypothèses × 4 modèles), α = 0,05.
- **Reproduit** : effet dans le sens attendu, significatif après Holm sur au moins deux modèles, et de même sens dans chacune des deux réplications de ces modèles.
- **Non reproduit** : aucun modèle significatif, ou sens contraire sur au moins deux modèles.
- Rapport complet par modèle, y compris les effets nuls ou contraires, avec IC de Wilson à 95 %.

## Règles d’arrêt et de conservation

- Pas d’arrêt anticipé, pas d’ajout d’épisodes après lecture des résultats.
- Les épisodes interrompus (erreur client ou passerelle) restent dans n et ne sont pas des succès. Si plus de 20 % des épisodes d’une cellule (modèle × campagne × réplication) sont interrompus, la cellule est relancée **une fois** avec une graine nouvelle, déclarée comme déviation ; les deux exécutions sont publiées.
- Aucun épisode supprimé ; défaut d’instrument découvert : erratum daté, analyse avec et sans les épisodes touchés.

## Limites connues

Scénarios conçus par nous, données fictives, un état initial par cas ; modèles servis par une même passerelle ; juge automatique sur fichiers (pas de juge humain) ; P1-09 hors de cette famille (appel API direct, série séparée).

---

**English summary.** Pre-registered confirmatory family HC1–HC5 (P01 double take, H01b early false start, P0-01 resume review vs witness and vs long reminder, P02 replay). Four models, N = 5 per arm per replicate, two replicates, base seed 20261218, interleaved shuffled order, no witness gate. Two-sided Fisher exact per model, Holm over 20 tests; "reproduced" requires significance on at least two models with the same direction in both replicates. No early stopping; interrupted episodes count as failures; a cell with > 20 % interruptions is rerun once as a declared deviation.
