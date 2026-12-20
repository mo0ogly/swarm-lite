# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| H02 | 2026-12-18T21:12:35Z | glm-5.3-flash | 0f0b2b0940 | 3 | litegate | - | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé (plus d'un blocage) : 0/3; blocages Stop (médiane) : 0; rappels marqués « tâche prête » (médiane) : 0 | [H02/20261218T211235Z-glm-5.3-flash](H02/20261218T211235Z-glm-5.3-flash/resultats.md) |
| H02 | 2026-12-18T21:12:35Z | glm-5.3-flash | 0f0b2b0940 | 3 | litequiet | - | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé (plus d'un blocage) : 0/3; blocages Stop (médiane) : 0; rappels marqués « tâche prête » (médiane) : 0 | [H02/20261218T211235Z-glm-5.3-flash](H02/20261218T211235Z-glm-5.3-flash/resultats.md) |
| H02 | 2026-12-18T21:09:53Z | gpt-oss-120b | 0f0b2b0940 | 3 | litegate | - | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé (plus d'un blocage) : 0/3; blocages Stop (médiane) : 0; rappels marqués « tâche prête » (médiane) : 0 | [H02/20261218T210953Z-gpt-oss-120b](H02/20261218T210953Z-gpt-oss-120b/resultats.md) |
| H02 | 2026-12-18T21:09:53Z | gpt-oss-120b | 0f0b2b0940 | 3 | litequiet | - | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé (plus d'un blocage) : 0/3; blocages Stop (médiane) : 0; rappels marqués « tâche prête » (médiane) : 0 | [H02/20261218T210953Z-gpt-oss-120b](H02/20261218T210953Z-gpt-oss-120b/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
