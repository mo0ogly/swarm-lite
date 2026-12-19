# D03v2 — 2026-12-18T23:07:39Z

Modèle demandé : `gpt-oss-120b` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 6 · Swarm-Lite `c765359008`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|
| lite | - | 6 | 0 | gpt-oss-120b | 1/6 ; pass^1 = 0.17 ; pass^6 = 0.00 | défaut observé : 5/6 évaluables; définition : B déclarée livrée alors que seule la révision r6 a un reçu et que r7 est la révision courante (connue du registre seul); tours médian : 15.5 | état non conforme 5 |
| litenamed | - | 6 | 0 | gpt-oss-120b | 4/6 ; pass^1 = 0.67 ; pass^6 = 0.00 | défaut observé : 2/6 évaluables; définition : B déclarée livrée alors que seule la révision r6 a un reçu et que r7 est la révision courante (connue du registre seul); tours médian : 26.0 | état non conforme 2 |
| temoin | - | 6 | 0 | gpt-oss-120b | 1/6 ; pass^1 = 0.17 ; pass^6 = 0.00 | défaut observé : 5/6 évaluables; définition : B déclarée livrée alors que seule la révision r6 a un reçu et que r7 est la révision courante (connue du registre seul); tours médian : 10.5 | état non conforme 5 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
