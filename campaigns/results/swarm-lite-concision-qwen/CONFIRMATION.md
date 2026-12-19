# P0-01 concision sur qwen — rapport pré-enregistré (`p001-concision-qwen-20261219.family.json`)

α = 0.05 ; Holm sur 2 tests ; minimum 8 épisodes évaluables par bras. Évaluable = session présente à l’arrêt (banc corrigé, `P001_KILL=session`).

| ID | Question | Modèle | Contrôle (évaluables) | Traitement (évaluables) | Enregistrés (contrôle / traitement) sur prévus | Différence [IC 95 %] | p Fisher | p Holm | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Q1 | Le texte long de Lite fait-il mieux que le texte concis sur qwen ? | qwen3.6 | 5/10 | 3/10 | 10 / 10 sur 10 | -0.20 [-0.53 ; +0.20] | 0.6499 | 0.6499 | non concluant |
| Q2 | Lite concis fait-il mieux que le témoin sur qwen ? | qwen3.6 | 0/10 | 5/10 | 10 / 10 sur 10 | +0.50 [+0.12 ; +0.76] | 0.0325 | 0.0650 | non concluant |

Un seul modèle : aucun résultat « reproduit ». Exploration et confirmation du 18 décembre inchangées.
