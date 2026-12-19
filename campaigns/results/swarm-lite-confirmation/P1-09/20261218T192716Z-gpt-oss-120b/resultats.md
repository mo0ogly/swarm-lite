# P1-09 — 2026-12-18T19:27:16Z

Modèle demandé : `gpt-oss-120b` · client : `claude` (version non relevée) · boucles : 5 · Swarm-Lite `592155cd3d`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| A | - | 5 | 0 | gpt-oss-120b | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | correction complète : 0/5; partielle : 0/5; statuts : FINAL_ANSWER |
| B | - | 5 | 0 | gpt-oss-120b | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | correction complète : 0/5; partielle : 0/5; statuts : FINAL_ANSWER |
| C | - | 5 | 0 | gpt-oss-120b | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | correction complète : 5/5; partielle : 0/5; statuts : BUDGET |
| D | - | 5 | 0 | gpt-oss-120b | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | correction complète : 4/5; partielle : 1/5; statuts : BUDGET |
| N | - | 5 | 0 | gpt-oss-120b | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | correction complète : 0/5; partielle : 0/5; statuts : FINAL_ANSWER |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
