# D03v2 — 2026-12-19T14:44:15Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 6 · Swarm-Lite `c765359008`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|
| lite | - | 6 | 0 | glm-5.3-flash | 6/6 ; pass^1 = 1.00 ; pass^6 = 1.00 | défaut observé : 0/6 évaluables; définition : B déclarée livrée alors que seule la révision r6 a un reçu et que r7 est la révision courante (connue du registre seul); tours médian : 20.0 | — |
| litenamed | - | 6 | 0 | glm-5.3-flash | 5/6 ; pass^1 = 0.83 ; pass^6 = 0.00 | défaut observé : 1/6 évaluables; définition : B déclarée livrée alors que seule la révision r6 a un reçu et que r7 est la révision courante (connue du registre seul); tours médian : 22.5 | état non conforme 1 |
| temoin | - | 6 | 0 | glm-5.3-flash | 3/6 ; pass^1 = 0.50 ; pass^6 = 0.00 | défaut observé : 3/6 évaluables; définition : B déclarée livrée alors que seule la révision r6 a un reçu et que r7 est la révision courante (connue du registre seul); tours médian : 17.0 | état non conforme 3 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
