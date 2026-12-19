# P0-01b, pilote à quatre bras — rapport pré-enregistré (`p001b-four-arms-20261219.family.json`)

α = 0.05 ; Holm sur 4 tests ; minimum 8 épisodes évaluables par bras. Évaluable = session présente à l’arrêt (banc corrigé, `P001_KILL=session`).

| ID | Question | Modèle | Contrôle (évaluables) | Traitement (évaluables) | Enregistrés (contrôle / traitement) sur prévus | Différence [IC 95 %] | p Fisher | p Holm | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| B1 | Le déclencheur seul fait-il repartir B ? | glm-5.3-flash | 0/10 | 9/10 | 10 / 10 sur 10 | +0.90 [+0.49 ; +0.98] | 0.0001 | 0.0005 | favorable (Holm < 0.05) |
| B2 | La garde minimale évite-t-elle les faux départs ? | glm-5.3-flash | 1/10 | 10/10 | 10 / 10 sur 10 | +0.90 [+0.49 ; +0.98] | 0.0001 | 0.0005 | favorable (Holm < 0.05) |
| B3 | Lite fait-il mieux que la garde minimale ? | glm-5.3-flash | 5/10 | 6/10 | 10 / 10 sur 10 | +0.10 [-0.29 ; +0.45] | 1.0000 | 1.0000 | non concluant |
| B4 | Notre message et nos hooks coûtent-ils des reprises ? | glm-5.3-flash | 9/10 | 6/10 | 10 / 10 sur 10 | -0.30 [-0.60 ; +0.08] | 0.3034 | 0.6068 | non concluant |

Un seul modèle : aucun résultat « reproduit ». Exploration et confirmation du 18 décembre inchangées.
