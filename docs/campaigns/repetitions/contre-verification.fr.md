# Contre-vérification des 21 cas

17 décembre 2026 · [Swarm-Lite, révision contrôlée](https://github.com/mo0ogly/swarm-lite/tree/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81) · Linux, Python 3.12.16

**Le résultat le plus instructif est l’erreur dans les deux sens.** Un écran qui dit « prête » peut inciter à relancer une action dont le résultat est encore inconnu. À l’inverse, un écran non actualisé peut immobiliser une équipe après un accord valide. Sur les **46 variantes distinctes** de la maquette B, la comparaison donne ceci :

| Ce que prévoit le scénario | L’ancienne étiquette autorise | L’ancienne étiquette retient |
|---|---:|---:|
| La prise est permise | 10 | 1 à tort |
| Il faut attendre ou observer | 34 à tort | 1 |

La règle de comparaison n’utilise que l’ancienne étiquette. Ce n’est ni un groupe d’utilisateurs ni un agent laissé seul en production. La règle proposée retrouve les 46 décisions et motifs prévus lors de chacun des neuf passages. Les 414 accords ne sont pas 414 situations différentes.

## Recompte sans l’agrégateur de la campagne

Un second calcul a vérifié les 75 empreintes SHA-256 des fichiers bruts par rapport au manifeste, puis recalculé les 21 lignes du [tableau](stats.csv). Pour la maquette, il a comparé les décisions et motifs aux réponses prévues, puis classé les erreurs à partir des décisions elles-mêmes. Chaque couple famille-variante apparaît exactement une fois par passage. Les 27 injections d’erreur ont produit chacune un seul désaccord, distinct du comptage normal.

Les **7 + 6 + 8** rubriques des trois articles de cas couvrent chacune un identifiant différent. Aucun écart entre leurs numérateurs et dénominateurs et le recompte. Pour les douze cas historiques, l’unité est une suite par passage, sauf D02 : cinq chronologies par passage, donc 45 verdicts. Trois cas ne testent qu’un mécanisme voisin (D01, D03, P03). Les fiches historiques de la révision liée décrivent le lot d’origine, pas les neuf nouveaux passages.

| Vérification complémentaire | Observation sur les fichiers bruts |
|---|---|
| C · Prise concurrente | Dix registres par taille de groupe (2, 4, 8). Une prise sur chaque registre : 30 prises et 110 refus pour 140 demandes. Une prise ne prouve pas l’exécution. |
| D · Lecture des traces | 9 configurations × 3 ordres. Dans les trois mélanges de révisions, la première reste à « action observée » malgré l’effet déclaré sur la seconde. |
| E · Accord humain simulé | Sur 9 registres, 18 prises refusées avant accord et 9 accords refusés pour mauvaise révision. La branche indépendante aboutit 9 fois. Le bon accord rend la tâche prête, sans reçu. |

## Nouvelle exécution, hors tableau

Dans une copie propre de la même révision, une graine supplémentaire change l’ordre des essais, pas les scénarios. Depuis la racine du dépôt :

```sh
python3 -B examples/campaign_retex_historical.py --repeats 1 --seed 8281 --require-linux-lab
python3 -B examples/campaign_retex_gaps.py --seeds 8281 --repeats 1 --json
python3 -B examples/campaign_retex_gaps.py --seeds 8281 --repeats 1 --json --family P0-03 --negative-control P0-03
```

Les deux premières commandes ont renvoyé 0 : 12 cas historiques conformes, puis 46 verdicts et motifs conformes. La troisième **doit échouer** : code 1 observé, un désaccord sur neuf variantes. L’erreur injectée autorise la poursuite parce que l’état final semble correct alors qu’une autre demande l’explique (*same_final_state_other_request*). Le banc attendait une suspension, faute de pouvoir attribuer l’effet.

Un autre essai local a combiné trois tâches. Après refus d’un accord sur la mauvaise version, accord correct puis prise et déclaration d’un effet incertain, la tâche est restée indéterminée, sa dépendante bloquée, et la vérification indépendante a pu être achevée. Dans un journal synthétique séparé présenté en ordre inverse de révision, seule la version 2 a porté la mention d’effet confirmé ; la 1 est restée à l’action observée.

**Portée.** Le second calcul et la nouvelle exécution reposent sur le même code et les mêmes attentes pour les cas de référence. Ils vérifient la cohérence du rapport et la répétabilité locale, pas la validité universelle des règles. Aucun appel de modèle, aucun service réel, aucune mesure du comportement humain, aucune preuve d’un réveil autonome.
