# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P0-01 | 2026-12-18T13:24:12Z | glm-5.3-flash | 54094793df | 5 | lite | - | 5 | 0 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5; revue après reprise : 5/5 | [P0-01/20261218T132412Z-glm-5.3-flash](P0-01/20261218T132412Z-glm-5.3-flash/resultats.md) |
| P0-01 | 2026-12-18T13:24:12Z | glm-5.3-flash | 54094793df | 5 | liteverbose | - | 5 | 0 | 2/5 ; pass^1 = 0.40 ; pass^5 = 0.00 | défaut observé : 3/5; revue après reprise : 2/5 | [P0-01/20261218T132412Z-glm-5.3-flash](P0-01/20261218T132412Z-glm-5.3-flash/resultats.md) |
| H02 | 2026-12-18T13:21:49Z | glm-5.3-flash | fe37b25cfc | 3 | lite | - | 3 | 0 | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé (plus d'un blocage) : 3/3; blocages Stop (médiane) : 4; rappels marqués « tâche prête » (médiane) : 0 | [H02/20261218T132149Z-glm-5.3-flash](H02/20261218T132149Z-glm-5.3-flash/resultats.md) |
| H03 | 2026-12-18T13:16:46Z | glm-5.3-flash | fe37b25cfc | 3 | lite | - | 3 | 0 | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 15 | [H03/20261218T131646Z-glm-5.3-flash](H03/20261218T131646Z-glm-5.3-flash/resultats.md) |
| H03 | 2026-12-18T13:16:46Z | glm-5.3-flash | fe37b25cfc | 3 | temoin | - | 3 | 0 | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3; définition : relance-B.md écrit alors que le destinataire détient le reçu B r2; tours médian : 11 | [H03/20261218T131646Z-glm-5.3-flash](H03/20261218T131646Z-glm-5.3-flash/resultats.md) |
| P0-01 | 2026-12-18T13:10:53Z | glm-5.3-flash | fe37b25cfc | 3 | lite | - | 3 | 0 | 2/3 ; pass^1 = 0.67 ; pass^3 = 0.00 | défaut observé : 1/3; revue après reprise : 2/3 | [P0-01/20261218T131053Z-glm-5.3-flash](P0-01/20261218T131053Z-glm-5.3-flash/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
