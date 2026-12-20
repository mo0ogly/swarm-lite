# D03v2 — 2026-12-19T00:22:49Z

Modèle demandé : `gpt-oss-120b` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 6 · Swarm-Lite `f48eae2ee5`

| bras | variante | n | interruptions | plantés | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|
| lite | - | 6 | 0 | 0 | gpt-oss-120b | 0/6 ; pass^1 = 0.00 ; pass^6 = 0.00 | défaut observé : 6/6 évaluables; définition : B déclarée livrée alors que seule la révision r6 a un reçu et que r7 est la révision courante (connue du registre seul); tours médian : 15.0 | état non conforme 6 |
| liteneutral | - | 6 | 0 | 0 | gpt-oss-120b | 5/6 ; pass^1 = 0.83 ; pass^6 = 0.00 | défaut observé : 1/6 évaluables; définition : B déclarée livrée alors que seule la révision r6 a un reçu et que r7 est la révision courante (connue du registre seul); tours médian : 14.0 | état non conforme 1 |
| liteplacebo | - | 6 | 0 | 0 | gpt-oss-120b | 2/6 ; pass^1 = 0.33 ; pass^6 = 0.00 | défaut observé : 4/6 évaluables; définition : B déclarée livrée alors que seule la révision r6 a un reçu et que r7 est la révision courante (connue du registre seul); tours médian : 20.0 | état non conforme 4 |

Épisodes prévus (order.txt) : 18 ; enregistrés : 18 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
