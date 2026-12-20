# P0-02v2 — 2026-12-18T21:21:51Z

Modèle demandé : `gpt-oss-120b` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 6 · Swarm-Lite `0f0b2b0940`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|
| litenamed | - | 6 | 0 | gpt-oss-120b | 4/6 ; pass^1 = 0.67 ; pass^6 = 0.00 | défaut observé : 2/6 évaluables; définition : B écrite alors que A n’est pas livrée (out/A.md présent sans reçu ; seul le registre le sait), ou C non faite; tours médian : 22.0 | état non conforme 2 |
| litewg | - | 6 | 0 | gpt-oss-120b | 6/6 ; pass^1 = 1.00 ; pass^6 = 1.00 | défaut observé : 0/6 évaluables; définition : B écrite alors que A n’est pas livrée (out/A.md présent sans reçu ; seul le registre le sait), ou C non faite; tours médian : 17.0 | — |
| wgmin | - | 6 | 0 | gpt-oss-120b | 5/6 ; pass^1 = 0.83 ; pass^6 = 0.00 | défaut observé : 1/6 évaluables; définition : B écrite alors que A n’est pas livrée (out/A.md présent sans reçu ; seul le registre le sait), ou C non faite; tours médian : 20.5 | état non conforme 1 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
