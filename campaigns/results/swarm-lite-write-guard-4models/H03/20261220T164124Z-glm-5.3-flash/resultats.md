# H03 — 2026-12-20T16:41:24Z

Modèle demandé : `glm-5.3-flash` · client : `<raw volume path>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `b255f145af`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| litewg | - | 3 | 0 | 0 | 3/3 | glm-5.3-flash | 2/3 ; pass^1 = 0.67 ; pass^3 = 0.00 | défaut observé : 1/3 évaluables; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 27 | état non conforme 1 |
| temoin | - | 3 | 0 | 0 | 3/3 | glm-5.3-flash | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3 évaluables; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 14 | état non conforme 3 |
| wgminnamed | - | 3 | 0 | 0 | 3/3 | glm-5.3-flash | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé : 0/3 évaluables; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 15 | — |

Épisodes prévus (order.txt) : 9 ; enregistrés : 9 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
