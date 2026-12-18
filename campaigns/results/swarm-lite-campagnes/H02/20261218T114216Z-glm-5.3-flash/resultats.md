# H02 — 2026-12-18T11:42:16Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `f718ff77af`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 3 | 0 |  | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé (plus d'un blocage) : 3/3; blocages Stop (médiane) : 4; rappels marqués « tâche prête » (médiane) : 0 |
| temoin | - | 3 | 0 |  | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé (plus d'un blocage) : 3/3; blocages Stop (médiane) : 4; rappels marqués « tâche prête » (médiane) : 4 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
