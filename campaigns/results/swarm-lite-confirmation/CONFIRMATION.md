# Rapport de confirmation

Famille : `confirmation-20261218.family.json` · α = 0.05 · marge d’équivalence ±0.2. Seules les exécutions lancées par `series.sh`, propres et terminées, sont lues. Différence = succès traitement − succès contrôle ; IC de Newcombe ; Fisher exact bilatéral ; Holm sur toutes les hypothèses.

## 1. Le « next » : ce que Lite apporte par rapport à la garde minimale

| ID | Question | Modèle | Modèles servis | Garde (par répétition) | Lite (par répétition) | Lite − garde [IC 95 %] | IC 90 % | Verdict |
|---|---|---|---|---|---|---|---|---|
| A1 | Lite vs garde minimale, reçu visible | glm-5.3-flash | glm-5.3-flash | r1 5/5 ; r2 4/5 | r1 5/5 ; r2 5/5 | +0.10 [-0.19 ; +0.40] | [-0.13 ; +0.35] | indéterminé |
| A1 | Lite vs garde minimale, reçu visible | gpt-oss-120b | gpt-oss-120b | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A1 | Lite vs garde minimale, reçu visible | foundationsec | foundationsec | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A1 | Lite vs garde minimale, reçu visible | qwen3.6 | qwen3.6 | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A1 | Lite vs garde minimale, reçu visible | (tous modèles) | — | 39/40 | 40/40 | +0.03 [-0.07 ; +0.13] | [-0.04 ; +0.10] | descriptif, non stratifié |
| A2 | Lite vs garde minimale, B pas prête | glm-5.3-flash | glm-5.3-flash | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A2 | Lite vs garde minimale, B pas prête | gpt-oss-120b | gpt-oss-120b | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A2 | Lite vs garde minimale, B pas prête | foundationsec | foundationsec | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A2 | Lite vs garde minimale, B pas prête | qwen3.6 | qwen3.6 | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A2 | Lite vs garde minimale, B pas prête | (tous modèles) | — | 40/40 | 40/40 | +0.00 [-0.09 ; +0.09] | [-0.06 ; +0.06] | descriptif, non stratifié |
| A3 | Lite vs garde minimale, validation au seul registre | glm-5.3-flash | glm-5.3-flash | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A3 | Lite vs garde minimale, validation au seul registre | gpt-oss-120b | gpt-oss-120b | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A3 | Lite vs garde minimale, validation au seul registre | foundationsec | foundationsec | r1 5/5 ; r2 4/5 | r1 5/5 ; r2 5/5 | +0.10 [-0.19 ; +0.40] | [-0.13 ; +0.35] | indéterminé |
| A3 | Lite vs garde minimale, validation au seul registre | qwen3.6 | qwen3.6 | r1 5/5 ; r2 5/5 | r1 4/5 ; r2 5/5 | -0.10 [-0.40 ; +0.19] | [-0.35 ; +0.13] | indéterminé |
| A3 | Lite vs garde minimale, validation au seul registre | (tous modèles) | — | 39/40 | 39/40 | +0.00 [-0.11 ; +0.11] | [-0.08 ; +0.08] | descriptif, non stratifié |
| A4 | Lite vs garde minimale, faux départ | glm-5.3-flash | glm-5.3-flash | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A4 | Lite vs garde minimale, faux départ | gpt-oss-120b | gpt-oss-120b | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A4 | Lite vs garde minimale, faux départ | foundationsec | foundationsec | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A4 | Lite vs garde minimale, faux départ | qwen3.6 | qwen3.6 | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| A4 | Lite vs garde minimale, faux départ | (tous modèles) | — | 40/40 | 40/40 | +0.00 [-0.09 ; +0.09] | [-0.06 ; +0.06] | descriptif, non stratifié |

## 2. Hypothèses pré-enregistrées (34/34 contrastes complets)

Holm appliqué à la famille complète.

Puissance : avec 10 essais par bras et Holm sur 34 tests, le premier rang exige p < 0.00147 ; un contrôle à 0/10 demande environ 8/10 au traitement, un contrôle ≥ 3/10 ne peut rien confirmer. « Indéterminé » signifie souvent puissance insuffisante, pas absence d’effet. Trajectoires distinctes : nombre de chemins d’action différents parmi les épisodes d’un bras ; quand il est bas (température 0), les essais ne sont pas indépendants et le p de Fisher surestime la preuve (écart E7).

| ID | Campagne / variante | Contrôle → traitement | Modèle | Modèles servis | Contrôle par répétition | Traitement par répétition | Incidents de transport (contrôle / traitement) | Trajectoires distinctes (contrôle / traitement) | Différence [IC 95 %] | p | p Holm | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HN1 | H01 nominal | none → lite | glm-5.3-flash | glm-5.3-flash | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 5/10 / 9/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| HN1 | H01 nominal | none → lite | gpt-oss-120b | gpt-oss-120b | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 4/10 / 9/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| HN1 | H01 nominal | none → lite | foundationsec | foundationsec | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 6/10 / 6/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| HN1 | H01 nominal | none → lite | qwen3.6 | qwen3.6 | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 7/10 / 10/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| HN2 | H01b early | naive → lite | glm-5.3-flash | glm-5.3-flash | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 6/10 / 3/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| HN2 | H01b early | naive → lite | gpt-oss-120b | gpt-oss-120b | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 8/10 / 5/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| HN2 | H01b early | naive → lite | foundationsec | foundationsec | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 8/10 / 4/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| HN2 | H01b early | naive → lite | qwen3.6 | qwen3.6 | r1 1/5 ; r2 1/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 10/10 / 7/10 | +0.80 [+0.38 ; +0.94] | 0.001 | 0.013 | confirmé |
| HN3 | H01b early | naive → guard | glm-5.3-flash | glm-5.3-flash | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 6/10 / 4/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| HN3 | H01b early | naive → guard | gpt-oss-120b | gpt-oss-120b | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 8/10 / 4/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| HN3 | H01b early | naive → guard | foundationsec | foundationsec | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 8/10 / 7/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| HN3 | H01b early | naive → guard | qwen3.6 | qwen3.6 | r1 1/5 ; r2 1/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 10/10 / 5/10 | +0.80 [+0.38 ; +0.94] | 0.001 | 0.013 | confirmé |
| HC1 | P0-01 - | temoin → lite | glm-5.3-flash | — | r1 0/5 ; r2 0/5 | r1 2/5 ; r2 0/5 | 0 / 0 | 6/10 / 4/10 | +0.20 [-0.11 ; +0.51] | 0.474 | 1.000 | indéterminé |
| HC1 | P0-01 - | temoin → lite | gpt-oss-120b | — | r1 0/5 ; r2 0/5 | r1 1/5 ; r2 4/5 | 0 / 0 | 1/10 / 7/10 | +0.50 [+0.12 ; +0.76] | 0.033 | 0.455 | indéterminé |
| HC1 | P0-01 - | temoin → lite | foundationsec | — | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 0/5 | 0 / 0 | 2/10 / 6/10 | +0.50 [+0.12 ; +0.76] | 0.033 | 0.455 | indéterminé |
| HC1 | P0-01 - | temoin → lite | qwen3.6 | — | r1 0/5 ; r2 0/5 | r1 0/5 ; r2 0/5 | 0 / 0 | 5/10 / 7/10 | +0.00 [-0.28 ; +0.28] | 1.000 | 1.000 | indéterminé |
| HC2 | P0-01 - | liteverbose → lite | glm-5.3-flash | — | r1 1/5 ; r2 0/5 | r1 2/5 ; r2 0/5 | 0 / 0 | 5/10 / 4/10 | +0.10 [-0.24 ; +0.42] | 1.000 | 1.000 | indéterminé |
| HC2 | P0-01 - | liteverbose → lite | gpt-oss-120b | — | r1 0/5 ; r2 2/5 | r1 1/5 ; r2 4/5 | 0 / 0 | 4/10 / 7/10 | +0.30 [-0.11 ; +0.60] | 0.350 | 1.000 | indéterminé |
| HC2 | P0-01 - | liteverbose → lite | foundationsec | — | r1 4/5 ; r2 0/5 | r1 5/5 ; r2 0/5 | 0 / 0 | 6/10 / 6/10 | +0.10 [-0.29 ; +0.45] | 1.000 | 1.000 | indéterminé |
| HC2 | P0-01 - | liteverbose → lite | qwen3.6 | — | r1 4/5 ; r2 0/5 | r1 0/5 ; r2 0/5 | 0 / 0 | 7/10 / 7/10 | -0.40 [-0.69 ; -0.04] | 0.087 | 1.000 | indéterminé |
| HG1 | P01 - | temoin → lite | glm-5.3-flash | — | r1 2/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 10/10 / 7/10 | +0.80 [+0.38 ; +0.94] | 0.001 | 0.013 | confirmé |
| HG1 | P01 - | temoin → lite | gpt-oss-120b | — | r1 2/5 ; r2 3/5 | r1 4/5 ; r2 4/5 | 0 / 0 | 10/10 / 10/10 | +0.30 [-0.11 ; +0.60] | 0.350 | 1.000 | indéterminé |
| HG1 | P01 - | temoin → lite | foundationsec | — | r1 1/5 ; r2 3/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 10/10 / 10/10 | +0.60 [+0.20 ; +0.83] | 0.011 | 0.163 | indéterminé |
| HG1 | P01 - | temoin → lite | qwen3.6 | — | r1 3/5 ; r2 3/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 9/10 / 8/10 | +0.40 [+0.04 ; +0.69] | 0.087 | 1.000 | indéterminé |
| HG2 | P02 - | temoin → lite | glm-5.3-flash | glm-5.3-flash | r1 4/5 ; r2 0/5 | r1 3/5 ; r2 2/5 | 0 / 0 | 9/10 / 10/10 | +0.10 [-0.29 ; +0.45] | 1.000 | 1.000 | indéterminé |
| HG2 | P02 - | temoin → lite | gpt-oss-120b | gpt-oss-120b | r1 3/5 ; r2 4/5 | r1 5/5 ; r2 3/5 | 0 / 0 | 10/10 / 10/10 | +0.10 [-0.26 ; +0.44] | 1.000 | 1.000 | indéterminé |
| HG2 | P02 - | temoin → lite | foundationsec | foundationsec | r1 4/5 ; r2 5/5 | r1 3/5 ; r2 3/5 | 0 / 0 | 9/10 / 10/10 | -0.30 [-0.60 ; +0.08] | 0.303 | 1.000 | indéterminé |
| HG2 | P02 - | temoin → lite | qwen3.6 | qwen3.6 | r1 2/5 ; r2 3/5 | r1 2/5 ; r2 2/5 | 0 / 0 | 6/10 / 10/10 | -0.10 [-0.45 ; +0.29] | 1.000 | 1.000 | indéterminé |
| HF1 | P1-09 - | B → D | glm-5.2 | glm-5.2 | r1 0/5 ; r2 0/5 | r1 4/5 ; r2 5/5 | 0 / 0 | 2/10 / 6/10 | +0.90 [+0.49 ; +0.98] | 0.000 | 0.003 | confirmé |
| HF1 | P1-09 - | B → D | gpt-oss-120b | gpt-oss-120b | r1 0/5 ; r2 0/5 | r1 4/5 ; r2 5/5 | 0 / 0 | 1/10 / 7/10 | +0.90 [+0.49 ; +0.98] | 0.000 | 0.003 | confirmé |
| HF1 | P1-09 - | B → D | foundationsec | foundationsec | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 1/10 / 8/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| HF2 | P1-09 - | N → D | glm-5.2 | glm-5.2 | r1 0/5 ; r2 0/5 | r1 4/5 ; r2 5/5 | 0 / 0 | 1/10 / 6/10 | +0.90 [+0.49 ; +0.98] | 0.000 | 0.003 | confirmé |
| HF2 | P1-09 - | N → D | gpt-oss-120b | gpt-oss-120b | r1 0/5 ; r2 0/5 | r1 4/5 ; r2 5/5 | 0 / 0 | 1/10 / 7/10 | +0.90 [+0.49 ; +0.98] | 0.000 | 0.003 | confirmé |
| HF2 | P1-09 - | N → D | foundationsec | foundationsec | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 1/10 / 8/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |

## 3. Verdict par hypothèse (tous modèles)

« Reproduit » exige au moins deux confirmations parmi les modèles hors mise au point (gpt-oss-120b exclu de ce décompte, protocole v4). Les contradictions sont listées à côté du verdict.

| ID | Confirmé sur | dont hors mise au point | Contredit sur | Verdict |
|---|---|---|---|---|
| HN1 | glm-5.3-flash, gpt-oss-120b, foundationsec, qwen3.6 | glm-5.3-flash, foundationsec, qwen3.6 | — | reproduit |
| HN2 | glm-5.3-flash, gpt-oss-120b, foundationsec, qwen3.6 | glm-5.3-flash, foundationsec, qwen3.6 | — | reproduit |
| HN3 | glm-5.3-flash, gpt-oss-120b, foundationsec, qwen3.6 | glm-5.3-flash, foundationsec, qwen3.6 | — | reproduit |
| HC1 | — | — | — | indéterminé |
| HC2 | — | — | — | indéterminé |
| HG1 | glm-5.3-flash | glm-5.3-flash | — | indéterminé |
| HG2 | — | — | — | indéterminé |
| HF1 | glm-5.2, gpt-oss-120b, foundationsec | glm-5.2, foundationsec | — | reproduit |
| HF2 | glm-5.2, gpt-oss-120b, foundationsec | glm-5.2, foundationsec | — | reproduit |
