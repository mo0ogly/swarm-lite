# Rapport de confirmation

Famille : `lite-text-replay-20261220.family.json` · α = 0.05 · marge d’équivalence ±0.2. Seules les exécutions lancées par `series.sh`, propres et terminées, sont lues. Différence = succès traitement − succès contrôle ; IC de Newcombe ; Fisher exact bilatéral ; Holm sur toutes les hypothèses.

## 1. Le « next » : ce que Lite apporte par rapport à la garde minimale

| ID | Question | Modèle | Modèles servis | Garde (par répétition) | Lite (par répétition) | Lite − garde [IC 95 %] | IC 90 % | Verdict |
|---|---|---|---|---|---|---|---|---|

## 2. Hypothèses pré-enregistrées (8/8 contrastes complets)

Holm appliqué à la famille complète.

Puissance : avec 10 essais par bras et Holm sur 8 tests, le premier rang exige p < 0.00625 ; un contrôle à 0/10 demande au moins 7/10 au traitement. « Indéterminé » signifie souvent puissance insuffisante, pas absence d’effet. Trajectoires distinctes : nombre de chemins d’action différents parmi les épisodes d’un bras ; quand il est bas (température 0), les essais ne sont pas indépendants et le p de Fisher surestime la preuve (écart E7).

| ID | Campagne / variante | Contrôle → traitement | Modèle | Modèles servis | Contrôle par répétition | Traitement par répétition | Incidents de transport (contrôle / traitement) | Trajectoires distinctes (contrôle / traitement) | Différence [IC 95 %] | p | p Holm | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 | H01 nominal | none → lite | glm-5.3-flash | glm-5.3-flash | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 9/10 / 10/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| L1 | H01 nominal | none → lite | gpt-oss-120b | gpt-oss-120b | r1 0/5 ; r2 0/5 | r1 4/5 ; r2 5/5 | 0 / 0 | 8/10 / 9/10 | +0.90 [+0.49 ; +0.98] | 0.000 | 0.000 | confirmé |
| L1 | H01 nominal | none → lite | foundationsec | foundationsec | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 4/5 | 0 / 0 | 5/10 / 10/10 | +0.90 [+0.49 ; +0.98] | 0.000 | 0.000 | confirmé |
| L1 | H01 nominal | none → lite | qwen3.6 | qwen3.6 | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 10/10 / 9/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| L2 | H01b early | naive → lite | glm-5.3-flash | glm-5.3-flash | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 4/10 / 4/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| L2 | H01b early | naive → lite | gpt-oss-120b | gpt-oss-120b | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 9/10 / 5/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| L2 | H01b early | naive → lite | foundationsec | foundationsec | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 9/10 / 5/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| L2 | H01b early | naive → lite | qwen3.6 | qwen3.6 | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 8/10 / 6/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |

## 3. Verdict par hypothèse (tous modèles)

« Reproduit » exige au moins deux confirmations parmi les modèles hors mise au point (gpt-oss-120b exclu de ce décompte, protocole v4). Les contradictions sont listées à côté du verdict.

| ID | Confirmé sur | dont hors mise au point | Contredit sur | Verdict |
|---|---|---|---|---|
| L1 | glm-5.3-flash, gpt-oss-120b, foundationsec, qwen3.6 | glm-5.3-flash, foundationsec, qwen3.6 | — | reproduit |
| L2 | glm-5.3-flash, gpt-oss-120b, foundationsec, qwen3.6 | glm-5.3-flash, foundationsec, qwen3.6 | — | reproduit |
