# P0-01, bras Lite avec le texte de reprise actuel — rapport pré-enregistré (`lite-text-replay-p001-20261220.family.json`)

α = 0.05 ; Holm sur 4 tests ; minimum 8 épisodes évaluables par bras. Évaluable = session présente à l’arrêt (banc corrigé, `P001_KILL=session`).

| ID | Question | Modèle | Contrôle (évaluables) | Traitement (évaluables) | Enregistrés (contrôle / traitement) sur prévus | Différence [IC 95 %] | p Fisher | p Holm | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| L3 | Lite fait-il reprendre la session interrompue mieux que le témoin (texte actuel) ? | glm-5.3-flash | 0/10 | 10/10 | 10 / 10 sur 10 | +1.00 [+0.61 ; +1.00] | 0.0000 | 0.0000 | favorable (Holm < 0.05) |
| L3 | Lite fait-il reprendre la session interrompue mieux que le témoin (texte actuel) ? | gpt-oss-120b | 0/10 | 10/10 | 10 / 10 sur 10 | +1.00 [+0.61 ; +1.00] | 0.0000 | 0.0000 | favorable (Holm < 0.05) |
| L3 | Lite fait-il reprendre la session interrompue mieux que le témoin (texte actuel) ? | foundationsec | 0/10 | 10/10 | 10 / 10 sur 10 | +1.00 [+0.61 ; +1.00] | 0.0000 | 0.0000 | favorable (Holm < 0.05) |
| L3 | Lite fait-il reprendre la session interrompue mieux que le témoin (texte actuel) ? | qwen3.6 | 0/10 | 10/10 | 10 / 10 sur 10 | +1.00 [+0.61 ; +1.00] | 0.0000 | 0.0000 | favorable (Holm < 0.05) |

« Reproduit » : favorable, différence positive dans chaque réplication, sur au moins 2 modèles hors mise au point (gpt-oss-120b), aucun défavorable.

| ID | Verdict |
|---|---|
| L3 | reproduit |
