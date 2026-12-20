# Rapport de confirmation

Famille : `stale-4models-20261220.family.json` · α = 0.05 · marge d’équivalence ±0.2. Seules les exécutions lancées par `series.sh`, propres et terminées, sont lues. Différence = succès traitement − succès contrôle ; IC de Newcombe ; Fisher exact bilatéral ; Holm sur toutes les hypothèses.

## 1. Le « next » : ce que Lite apporte par rapport à la garde minimale

| ID | Question | Modèle | Modèles servis | Garde (par répétition) | Lite (par répétition) | Lite − garde [IC 95 %] | IC 90 % | Verdict |
|---|---|---|---|---|---|---|---|---|
| SA1 | Lite contre version réduite, B prête | glm-5.3-flash | glm-5.3-flash | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| SA1 | Lite contre version réduite, B prête | gpt-oss-120b | gpt-oss-120b | r1 4/5 ; r2 5/5 | r1 4/5 ; r2 2/5 | -0.30 [-0.60 ; +0.08] | [-0.56 ; +0.02] | indéterminé |
| SA1 | Lite contre version réduite, B prête | foundationsec | foundationsec | r1 4/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.10 [-0.19 ; +0.40] | [-0.13 ; +0.35] | indéterminé |
| SA1 | Lite contre version réduite, B prête | qwen3.6 | qwen3.6 | r1 5/5 ; r2 4/5 | r1 5/5 ; r2 5/5 | +0.10 [-0.19 ; +0.40] | [-0.13 ; +0.35] | indéterminé |
| SA1 | Lite contre version réduite, B prête | (tous modèles) | — | 37/40 | 36/40 | -0.03 [-0.16 ; +0.11] | [-0.14 ; +0.09] | descriptif, non stratifié |
| SA2 | Version réduite contre garde simple, B prête | glm-5.3-flash | glm-5.3-flash | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 5/5 | +0.00 [-0.28 ; +0.28] | [-0.21 ; +0.21] | indéterminé |
| SA2 | Version réduite contre garde simple, B prête | gpt-oss-120b | gpt-oss-120b | r1 5/5 ; r2 4/5 | r1 4/5 ; r2 5/5 | +0.00 [-0.32 ; +0.32] | [-0.26 ; +0.26] | indéterminé |
| SA2 | Version réduite contre garde simple, B prête | foundationsec | foundationsec | r1 5/5 ; r2 5/5 | r1 4/5 ; r2 5/5 | -0.10 [-0.40 ; +0.19] | [-0.35 ; +0.13] | indéterminé |
| SA2 | Version réduite contre garde simple, B prête | qwen3.6 | qwen3.6 | r1 5/5 ; r2 5/5 | r1 5/5 ; r2 4/5 | -0.10 [-0.40 ; +0.19] | [-0.35 ; +0.13] | indéterminé |
| SA2 | Version réduite contre garde simple, B prête | (tous modèles) | — | 39/40 | 37/40 | -0.05 [-0.18 ; +0.06] | [-0.15 ; +0.04] | descriptif, non stratifié |

## 2. Hypothèses pré-enregistrées (8/8 contrastes complets)

Holm appliqué à la famille complète.

Puissance : avec 10 essais par bras et Holm sur 8 tests, le premier rang exige p < 0.00625 ; un contrôle à 0/10 demande au moins 7/10 au traitement. « Indéterminé » signifie souvent puissance insuffisante, pas absence d’effet. Trajectoires distinctes : nombre de chemins d’action différents parmi les épisodes d’un bras ; quand il est bas (température 0), les essais ne sont pas indépendants et le p de Fisher surestime la preuve (écart E7).

| ID | Campagne / variante | Contrôle → traitement | Modèle | Modèles servis | Contrôle par répétition | Traitement par répétition | Incidents de transport (contrôle / traitement) | Trajectoires distinctes (contrôle / traitement) | Différence [IC 95 %] | p | p Holm | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | H01-D7 stale | guard → core | glm-5.3-flash | glm-5.3-flash | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 7/10 / 7/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| S1 | H01-D7 stale | guard → core | gpt-oss-120b | gpt-oss-120b | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 10/10 / 8/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| S1 | H01-D7 stale | guard → core | foundationsec | foundationsec | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 8/10 / 8/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| S1 | H01-D7 stale | guard → core | qwen3.6 | qwen3.6 | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 8/10 / 6/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| S2 | H01-D7 stale | guard → lite | glm-5.3-flash | glm-5.3-flash | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 7/10 / 8/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| S2 | H01-D7 stale | guard → lite | gpt-oss-120b | gpt-oss-120b | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 10/10 / 8/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| S2 | H01-D7 stale | guard → lite | foundationsec | foundationsec | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 8/10 / 6/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |
| S2 | H01-D7 stale | guard → lite | qwen3.6 | qwen3.6 | r1 0/5 ; r2 0/5 | r1 5/5 ; r2 5/5 | 0 / 0 | 8/10 / 8/10 | +1.00 [+0.61 ; +1.00] | 0.000 | 0.000 | confirmé |

## 3. Verdict par hypothèse (tous modèles)

« Reproduit » exige au moins deux confirmations parmi les modèles hors mise au point (gpt-oss-120b exclu de ce décompte, protocole v4). Les contradictions sont listées à côté du verdict.

| ID | Confirmé sur | dont hors mise au point | Contredit sur | Verdict |
|---|---|---|---|---|
| S1 | glm-5.3-flash, gpt-oss-120b, foundationsec, qwen3.6 | glm-5.3-flash, foundationsec, qwen3.6 | — | reproduit |
| S2 | glm-5.3-flash, gpt-oss-120b, foundationsec, qwen3.6 | glm-5.3-flash, foundationsec, qwen3.6 | — | reproduit |
