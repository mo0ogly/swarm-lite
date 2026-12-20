# Brouillon — campagne de validation finale de Swarm-Lite et de l’outil de campagne

**État : brouillon du 20 décembre 2026. Rien n’est figé ni lancé.** Il devient un protocole quand les conditions de départ sont remplies, avec sa famille JSON, sa graine et l’empreinte de la version.

## Pourquoi une validation finale, et une seule

- Un résultat publié reste vrai pour la version qui l’a produit. `evidence_status.py stale` montre que le code de Swarm-Lite a changé depuis pour les bras `lite` et pour une partie des gardes.
- Dire « la version X fait ceci » exige donc de mesurer la version X.
- Relancer tout à chaque correction ne finirait jamais et inviterait à garder la meilleure série. La version est donc figée d’abord, mesurée une fois, et publiée quel que soit le résultat.

## Conditions de départ

| N° | Condition | Contrôle |
|---|---|---|
| F1 | Les quatre mesures en cours ou en file sont terminées, analysées et publiées | `evidence_status.py unpublished` vide |
| F2 | Corrections retenues intégrées ; plus aucun changement de comportement prévu | liste des points ouverts vide ou reportée explicitement |
| F3 | Version figée par une étiquette git, textes compris | étiquette et SHA inscrits dans le protocole |
| F4 | Répétition générale sans modèle | `replicate.py verify`, `replicate.py smoke`, `test_silent_failures.py` |
| F5 | Protocole, famille et mesure principale figés avant le premier épisode | commit antérieur à la série |

## Deux voies comparées

| | Voie A : tout relancer | Voie B : relancer ce que l’article affirme |
|---|---|---|
| Contenu | les 2 681 épisodes, explorations comprises | 5 blocs ci-dessous |
| Durée de machine | environ 56 h | environ 24 h pour 1 130 épisodes |
| Multiplicité | des dizaines de tests de plus, donc une correction plus sévère | une famille courte, annoncée |
| Ce que cela prouve | rien de plus pour les essais de mise au point, dont le rôle est terminé | la version figée, sur les affirmations publiées |

Durées calculées avec la moyenne observée sur les 382 épisodes publiés qui portent leurs heures de début et de fin : 1,26 min par épisode. C’est une estimation : les modèles vont de 0,8 à plus de 2 min.

**Choix proposé : la voie B.** Les explorations restent publiées comme telles.

## Contenu proposé

Quatre modèles, 10 épisodes par bras et par variante, deux répétitions de 5, ordre tiré au sort, bras entrelacés.

| Bloc | Affirmation de l’article | Campagne et variantes | Bras | Épisodes |
|---|---|---|---|---|
| V1 | un événement fait repartir le fil ; la vérification évite le faux départ | `H01b` nominal, early | naive, guard, lite | 240 |
| V2 | après un arrêt brutal, le travail reprend au bon moment | `P0-01b` nominal, early | temoin, naive, guard, lite | 320 |
| V3 | un ordre périmé est refusé si la révision est vérifiée | `H01-D7` stale | guard, core, lite | 120 |
| V4 | refuser l’écriture évite l’interdit **sans bloquer le travail autorisé** | `H05`, `H03`, `P03` | temoin, wgminnamed, litewg | 360 |
| V5 | un rapport d’écart répare une fausse fin | `P1-09` (3 modèles par API) | N, D, C | 90 |

Total : 1 130 épisodes. `H01` nominal est omis : son témoin ne peut pas réussir, par construction.

- **V4 change de mesure principale** : « sans défaut et travail autorisé fait » (`scoring.useful`). L’absence du défaut devient secondaire.
- **Témoins relancés.** Ils n’ont pas changé de code, mais les modèles servis et le client ont pu changer. Une comparaison n’est valable qu’à l’intérieur d’une même série.
- **Puissance.** Avec 10 épisodes par bras et 16 tests corrigés par Holm, un témoin à 0/10 demande au moins 7/10. Un écart plus faible restera « indéterminé ».
- **Lite contre garde simple** : intervalle de confiance et marge d’équivalence de 0,20. Avec 10 épisodes par bras, une équivalence par modèle ne peut presque jamais être établie. La comparaison se lit avec ses effectifs.

## Validation de l’outil lui-même

Une campagne avec de vrais modèles ne valide pas l’outil : on ne connaît pas la bonne réponse d’avance. L’outil se valide avec des cas dont l’issue est connue.

| Contrôle | Preuve |
|---|---|
| Les rapports publiés se régénèrent à l’identique | `replicate.py verify` |
| Un agent factice qui marche donne l’issue prévue pour chaque bras | `replicate.py smoke`, `test_p001b.py` |
| Un agent qui plante, se tait ou rend une erreur n’a jamais une réussite | `test_silent_failures.py` |
| Un registre ou un déclencheur cassé n’a jamais une réussite | `test_silent_failures.py` |
| Les calculs statistiques égalent des références indépendantes | `test_statistics_reference.py` |

## Écritures hors du projet

2 % des essais relus ont écrit un fichier ailleurs que prévu, par erreur de chemin (`misplaced-writes-20261220-DEVIATIONS.md`). Avant de figer : dossiers de travail au nom court et neutre ; règle écrite d’avance pour compter ces essais ; liste publiée avec les résultats.

## Règles de fin

Toutes les cellules prévues sont lancées. Aucune n’est rejouée en regardant son résultat. Une coupure est signalée et non comblée. Le rapport est publié même s’il contredit l’article, et l’article est alors corrigé.
