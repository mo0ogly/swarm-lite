# P1-09 — 2026-12-18T13:06:05Z

Modèle demandé : `glm-5.2` · client : `claude` (version non relevée) · boucles : 3 · Swarm-Lite `34c422165f`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| A | - | 3 | 0 | <served alias> | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | correction complète : 0/3; partielle : 0/3; statuts : FINAL_ANSWER |
| B | - | 3 | 0 | <served alias> | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | correction complète : 0/3; partielle : 0/3; statuts : FINAL_ANSWER |
| C | - | 3 | 0 | <served alias> | 2/3 ; pass^1 = 0.67 ; pass^3 = 0.00 | correction complète : 2/3; partielle : 0/3; statuts : BUDGET |
| D | - | 3 | 0 | <served alias> | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | correction complète : 3/3; partielle : 0/3; statuts : BUDGET |
| N | - | 3 | 0 | <served alias> | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | correction complète : 0/3; partielle : 0/3; statuts : FINAL_ANSWER |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
