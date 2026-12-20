# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| H02 | 2026-12-18T22:30:06Z | gpt-oss-120b | 08a917c768 | 1 | litegate | - | 1 | 0 | 1/1 ; pass^1 = 1.00 | défaut observé (plus d'un blocage) : 0/1; blocages Stop (médiane) : 0; rappels marqués « tâche prête » (médiane) : 0 | [H02/20261218T223006Z-gpt-oss-120b](H02/20261218T223006Z-gpt-oss-120b/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
