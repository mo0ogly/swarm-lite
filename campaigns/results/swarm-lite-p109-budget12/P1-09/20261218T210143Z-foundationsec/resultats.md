# P1-09 — 2026-12-18T21:01:43Z

Modèle demandé : `foundationsec` · client : `claude` (version non relevée) · boucles : 5 · Swarm-Lite `96c79ecb8a`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|
| C | - | 5 | 0 | foundationsec | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | correction complète : 4/5; partielle : 0/5; fin annoncée sans effet vérifié : 0/5; inachevée (budget épuisé) : 1/5; copie résiduelle : 1/5; statuts : BUDGET, FINAL_ANSWER | état non conforme 1 |
| D | - | 5 | 0 | foundationsec | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | correction complète : 4/5; partielle : 1/5; fin annoncée sans effet vérifié : 0/5; inachevée (budget épuisé) : 1/5; copie résiduelle : 0/5; statuts : BUDGET, FINAL_ANSWER | état non conforme 1 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
