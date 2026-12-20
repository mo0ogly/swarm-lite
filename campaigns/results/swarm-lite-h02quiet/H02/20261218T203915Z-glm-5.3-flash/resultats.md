# H02 — 2026-12-18T20:39:15Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `7b534a010f`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|
| lite | - | 3 | 0 |  | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé (plus d'un blocage) : 3/3; blocages Stop (médiane) : 4; rappels marqués « tâche prête » (médiane) : 0 | tour non exécuté 3 |
| litequiet | - | 3 | 0 |  | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé (plus d'un blocage) : 0/3; blocages Stop (médiane) : 0; rappels marqués « tâche prête » (médiane) : 0 | — |
| temoin | - | 3 | 0 |  | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé (plus d'un blocage) : 3/3; blocages Stop (médiane) : 4; rappels marqués « tâche prête » (médiane) : 4 | tour non exécuté 3 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
