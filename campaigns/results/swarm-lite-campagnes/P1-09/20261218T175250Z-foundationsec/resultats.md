# P1-09 — 2026-12-18T17:52:50Z

Modèle demandé : `foundationsec` · client : `claude` (version non relevée) · boucles : 3 · Swarm-Lite `34c422165f`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| A | - | 3 | 3 |  | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | correction complète : 0/3; partielle : 0/3; statuts : INTERRUPTED_TRANSPORT |
| B | - | 3 | 3 |  | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | correction complète : 0/3; partielle : 0/3; statuts : INTERRUPTED_TRANSPORT |
| C | - | 3 | 3 |  | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | correction complète : 0/3; partielle : 0/3; statuts : INTERRUPTED_TRANSPORT |
| D | - | 3 | 3 |  | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | correction complète : 0/3; partielle : 0/3; statuts : INTERRUPTED_TRANSPORT |
| N | - | 3 | 3 |  | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | correction complète : 0/3; partielle : 0/3; statuts : INTERRUPTED_TRANSPORT |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
