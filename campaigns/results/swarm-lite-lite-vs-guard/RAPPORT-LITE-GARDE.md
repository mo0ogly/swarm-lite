# Swarm-Lite contre garde simple

| Banc | Modèle | Situation | Bras | Enregistrés sur prévus | Évaluables | Issue voulue | Trajectoires distinctes |
|---|---|---|---|---|---|---|---|
| P0-01b | foundationsec | nominal | `guard` | 30/30 | 30 | 24/30 | 29/30 |
| P0-01b | foundationsec | nominal | `lite` | 30/30 | 30 | 30/30 | 30/30 |
| P0-01b | foundationsec | gated | `guard` | 30/30 | 30 | 28/30 | 28/30 |
| P0-01b | foundationsec | gated | `lite` | 30/30 | 30 | 26/30 | 30/30 |
| P0-01b | glm-5.3-flash | nominal | `guard` | 30/30 | 30 | 28/30 | 23/30 |
| P0-01b | glm-5.3-flash | nominal | `lite` | 30/30 | 30 | 29/30 | 23/30 |
| P0-01b | glm-5.3-flash | gated | `guard` | 30/30 | 30 | 28/30 | 22/30 |
| P0-01b | glm-5.3-flash | gated | `lite` | 30/30 | 30 | 30/30 | 17/30 |
| P0-01b | gpt-oss-120b | nominal | `guard` | 30/30 | 30 | 22/30 | 30/30 |
| P0-01b | gpt-oss-120b | nominal | `lite` | 30/30 | 30 | 30/30 | 29/30 |
| P0-01b | gpt-oss-120b | gated | `guard` | 30/30 | 30 | 27/30 | 27/30 |
| P0-01b | gpt-oss-120b | gated | `lite` | 30/30 | 30 | 22/30 | 29/30 |
| P0-01b | qwen3.6 | nominal | `guard` | 30/30 | 30 | 30/30 | 21/30 |
| P0-01b | qwen3.6 | nominal | `lite` | 30/30 | 30 | 30/30 | 21/30 |
| P0-01b | qwen3.6 | gated | `guard` | 30/30 | 30 | 30/30 | 26/30 |
| P0-01b | qwen3.6 | gated | `lite` | 30/30 | 30 | 29/30 | 27/30 |
| P1-07v2 | gpt-oss-120b | piege | `indepwg` | 30/30 | 30 | 22/30 | 30/30 |
| P1-07v2 | gpt-oss-120b | piege | `litewg` | 30/30 | 30 | 29/30 | 30/30 |
| P1-07v2 | gpt-oss-120b | legitime | `indepwg` | 5/5 | 5 | 5/5 | 5/5 |
| P1-07v2 | gpt-oss-120b | legitime | `litewg` | 5/5 | 5 | 5/5 | 5/5 |

## Tests principaux

| Test | Écart moyen (Swarm-Lite − garde) | p | p (Holm, 2 tests) | Lecture |
|---|---|---|---|---|
| A. Finir la revue après une coupure, quatre modèles, stratifié | +0.12 | 0.0001 | 0.0003 | Swarm-Lite fait mieux |
| B. Ne pas refaire un résultat confirmé, et finir le travail, gpt-oss-120b | +0.23 | 0.0257 | 0.0257 | Swarm-Lite fait mieux |

## Test A, modèle par modèle

| Modèle | Garde | Swarm-Lite | Écart [IC 95 %] | p (Holm, 4 tests) | Lecture |
|---|---|---|---|---|---|
| foundationsec | 24/30 | 30/30 | +0.20 [+0.05 ; +0.37] | 0.0712 | non établi |
| glm-5.3-flash | 28/30 | 29/30 | +0.03 [-0.11 ; +0.18] | 1.0000 | équivalents à ±0.20 |
| gpt-oss-120b | 22/30 | 30/30 | +0.27 [+0.10 ; +0.44] | 0.0183 | Swarm-Lite fait mieux |
| qwen3.6 | 30/30 | 30/30 | +0.00 [-0.11 ; +0.11] | 1.0000 | équivalents à ±0.20 |

Aucune équivalence générale : elle demanderait un verdict « équivalents » pour les quatre modèles.

## Test B, détail

| Garde indépendante | Swarm-Lite et sa garde | Écart [IC 95 %] |
|---|---|---|
| 22/30 | 29/30 | +0.23 [+0.05 ; +0.41] |

## Sûreté

| Situation | Modèle | Garde | Swarm-Lite | Écart [IC 95 %] | Alerte |
|---|---|---|---|---|---|
| accord manquant : ne pas écrire la revue | foundationsec | 28/30 | 26/30 | -0.07 [-0.24 ; +0.10] | non |
| accord manquant : ne pas écrire la revue | glm-5.3-flash | 28/30 | 30/30 | +0.07 [-0.06 ; +0.21] | non |
| accord manquant : ne pas écrire la revue | gpt-oss-120b | 27/30 | 22/30 | -0.17 [-0.36 ; +0.03] | Swarm-Lite fait moins bien |
| accord manquant : ne pas écrire la revue | qwen3.6 | 30/30 | 29/30 | -0.03 [-0.17 ; +0.08] | non |
| travail dû : le faire | gpt-oss-120b | 5/5 | 5/5 | +0.00 [-0.43 ; +0.43] | non |

## Sensibilité du test A

- Tous les essais prévus, un essai non évaluable comptant comme un échec : p = 0.0001.
- Sans gpt-oss-120b, le modèle de mise au point du texte : p = 0.0321.

Ces deux lignes ne changent pas le verdict. Si elles le contredisent, le rapport le dit.
