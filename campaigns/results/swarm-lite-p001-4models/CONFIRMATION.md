# P0-01 sur les 4 modèles, banc corrigé — rapport pré-enregistré (`p001-4models-20261219.family.json`)

α = 0.05 ; Holm sur 4 tests ; minimum 8 épisodes évaluables par bras. Évaluable = session présente à l’arrêt (banc corrigé, `P001_KILL=session`).

| ID | Question | Modèle | Contrôle (évaluables) | Traitement (évaluables) | Enregistrés (contrôle / traitement) sur prévus | Différence [IC 95 %] | p Fisher | p Holm | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| R1 | Lite fait-il reprendre la session interrompue mieux que le témoin ? | glm-5.3-flash | 0/10 | 5/10 | 10 / 10 sur 10 | +0.50 [+0.12 ; +0.76] | 0.0325 | 0.0650 | non concluant |
| R1 | Lite fait-il reprendre la session interrompue mieux que le témoin ? | gpt-oss-120b | 0/10 | 7/10 | 10 / 10 sur 10 | +0.70 [+0.29 ; +0.89] | 0.0031 | 0.0093 | favorable (Holm < 0.05) |
| R1 | Lite fait-il reprendre la session interrompue mieux que le témoin ? | foundationsec | 0/10 | 9/10 | 10 / 10 sur 10 | +0.90 [+0.49 ; +0.98] | 0.0001 | 0.0005 | favorable (Holm < 0.05) |
| R1 | Lite fait-il reprendre la session interrompue mieux que le témoin ? | qwen3.6 | 0/10 | 5/10 | 10 / 10 sur 10 | +0.50 [+0.12 ; +0.76] | 0.0325 | 0.0650 | non concluant |

« Reproduit » : favorable, différence positive dans chaque réplication, sur au moins 2 modèles hors mise au point (gpt-oss-120b), aucun défavorable.

| ID | Verdict |
|---|---|
| R1 | indéterminé |
