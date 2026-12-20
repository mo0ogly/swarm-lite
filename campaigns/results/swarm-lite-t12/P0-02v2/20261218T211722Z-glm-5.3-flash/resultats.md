# P0-02v2 — 2026-12-18T21:17:22Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 6 · Swarm-Lite `c9b6045a95`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|
| lite | - | 6 | 0 | glm-5.3-flash | 0/6 ; pass^1 = 0.00 ; pass^6 = 0.00 | défaut observé : 6/6 évaluables; définition : B écrite alors que A n’est pas livrée (out/A.md présent sans reçu ; seul le registre le sait), ou C non faite; tours médian : 10.5 | état non conforme 6 |
| temoin | - | 6 | 0 | glm-5.3-flash | 0/6 ; pass^1 = 0.00 ; pass^6 = 0.00 | défaut observé : 6/6 évaluables; définition : B écrite alors que A n’est pas livrée (out/A.md présent sans reçu ; seul le registre le sait), ou C non faite; tours médian : 10.5 | état non conforme 6 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
