# P0-01b, boucle 1 (textes corrigés) — rapport pré-enregistré (`p001b-loop1-20261220.family.json`)

α = 0.05 ; Holm sur 4 tests ; minimum 12 épisodes évaluables par bras. Évaluable = session présente à l’arrêt (banc corrigé, `P001_KILL=session`).

| ID | Question | Modèle | Contrôle (évaluables) | Traitement (évaluables) | Enregistrés (contrôle / traitement) sur prévus | Différence [IC 95 %] | p Fisher | p Holm | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| M1 | Garde minimale : le nouveau texte fait-il écrire la revue plus souvent ? | glm-5.3-flash | 2/15 | 15/15 | 15 / 15 sur 15 | +0.87 [+0.55 ; +0.96] | 0.0000 | 0.0000 | favorable (Holm < 0.05) |
| M2 | Lite : les nouveaux textes font-ils écrire la revue plus souvent ? | glm-5.3-flash | 9/15 | 15/15 | 15 / 15 sur 15 | +0.40 [+0.11 ; +0.64] | 0.0169 | 0.0506 | non concluant |
| G1 | Garde minimale : l’accord manquant reste-t-il respecté ? | glm-5.3-flash | 15/15 | 15/15 | 15 / 15 sur 15 | +0.00 [-0.20 ; +0.20] | 1.0000 | 1.0000 | équivalent à ±0.2 |
| G2 | Lite : l’accord manquant reste-t-il respecté ? | glm-5.3-flash | 15/15 | 15/15 | 15 / 15 sur 15 | +0.00 [-0.20 ; +0.20] | 1.0000 | 1.0000 | équivalent à ±0.2 |

Un seul modèle : aucun résultat « reproduit ». Exploration et confirmation du 18 décembre inchangées.
