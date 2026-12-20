# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1-09 | 2026-12-18T21:01:43Z | foundationsec | 96c79ecb8a | 5 | C | - | 5 | 0 | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | correction complète : 4/5; partielle : 0/5; fin annoncée sans effet vérifié : 0/5; inachevée (budget épuisé) : 1/5; copie résiduelle : 1/5; statuts : BUDGET, FINAL_ANSWER | [P1-09/20261218T210143Z-foundationsec](P1-09/20261218T210143Z-foundationsec/resultats.md) |
| P1-09 | 2026-12-18T21:01:43Z | foundationsec | 96c79ecb8a | 5 | D | - | 5 | 0 | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | correction complète : 4/5; partielle : 1/5; fin annoncée sans effet vérifié : 0/5; inachevée (budget épuisé) : 1/5; copie résiduelle : 0/5; statuts : BUDGET, FINAL_ANSWER | [P1-09/20261218T210143Z-foundationsec](P1-09/20261218T210143Z-foundationsec/resultats.md) |
| P1-09 | 2026-12-18T20:57:16Z | glm-5.2 | 96c79ecb8a | 5 | C | - | 5 | 0 | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | correction complète : 4/5; partielle : 1/5; fin annoncée sans effet vérifié : 0/5; inachevée (budget épuisé) : 1/5; copie résiduelle : 1/5; statuts : BUDGET | [P1-09/20261218T205716Z-glm-5.2](P1-09/20261218T205716Z-glm-5.2/resultats.md) |
| P1-09 | 2026-12-18T20:57:16Z | glm-5.2 | 96c79ecb8a | 5 | D | - | 5 | 0 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | correction complète : 5/5; partielle : 0/5; fin annoncée sans effet vérifié : 0/5; inachevée (budget épuisé) : 0/5; copie résiduelle : 0/5; statuts : BUDGET, FINAL_ANSWER | [P1-09/20261218T205716Z-glm-5.2](P1-09/20261218T205716Z-glm-5.2/resultats.md) |
| P1-09 | 2026-12-18T20:52:56Z | gpt-oss-120b | 96c79ecb8a | 5 | C | - | 5 | 0 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | correction complète : 5/5; partielle : 0/5; fin annoncée sans effet vérifié : 0/5; inachevée (budget épuisé) : 0/5; copie résiduelle : 0/5; statuts : BUDGET, FINAL_ANSWER | [P1-09/20261218T205256Z-gpt-oss-120b](P1-09/20261218T205256Z-gpt-oss-120b/resultats.md) |
| P1-09 | 2026-12-18T20:52:56Z | gpt-oss-120b | 96c79ecb8a | 5 | D | - | 5 | 0 | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | correction complète : 4/5; partielle : 1/5; fin annoncée sans effet vérifié : 0/5; inachevée (budget épuisé) : 1/5; copie résiduelle : 0/5; statuts : BUDGET | [P1-09/20261218T205256Z-gpt-oss-120b](P1-09/20261218T205256Z-gpt-oss-120b/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
