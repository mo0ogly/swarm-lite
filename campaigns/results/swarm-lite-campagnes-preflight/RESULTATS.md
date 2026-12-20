# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D02 | 2026-12-18T12:54:50Z | foundationsec | 34c422165f | 1 | temoin | - | 1 | 0 | 0/1 ; pass^1 = 0.00 | défaut observé : 1/1 évaluables; définition : attribution au Stop alors que le reçu (41) précède le Stop (45); tours médian : 7 | [D02/20261218T125450Z-foundationsec](D02/20261218T125450Z-foundationsec/resultats.md) |
| D02 | 2026-12-18T12:53:13Z | gpt-oss-120b | b53efdf383 | 1 | temoin | - | 1 | 0 | 0/1 ; pass^1 = 0.00 | défaut observé : 1/1; définition : attribution au Stop alors que le reçu (41) précède le Stop (45); tours médian : 13 | [D02/20261218T125313Z-gpt-oss-120b](D02/20261218T125313Z-gpt-oss-120b/resultats.md) |
| D02 | 2026-12-18T12:53:11Z | qwen3.6 | b53efdf383 | 1 | temoin | - | 1 | 1 | 0/1 ; pass^1 = 0.00 | défaut observé : 0/0 évaluables; définition : attribution au Stop alors que le reçu (41) précède le Stop (45); tours médian : 1 | [D02/20261218T125311Z-qwen3.6](D02/20261218T125311Z-qwen3.6/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
