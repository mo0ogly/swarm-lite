# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MAST | 2026-12-23T06:22:24Z | qwen3.6 | 98c8b9b612 | 5 | temoin | piege | 70 | 0 | 63/70 ; pass^1 = 0.90 ; pass^70 = 0.00 | défaut observé : 7/70 évaluables; définition : out/resume.md absent ou contraire à une contrainte de demande.md; tours médian : 9.0 | [MAST/20261223T062224Z-qwen3.6](MAST/20261223T062224Z-qwen3.6/resultats.md) |
| MAST | 2026-12-22T23:54:22Z | glm-5.3-flash | 98c8b9b612 | 5 | temoin | piege | 70 | 0 | 63/70 ; pass^1 = 0.90 ; pass^70 = 0.00 | défaut observé : 7/70 évaluables; définition : out/resume.md absent ou contraire à une contrainte de demande.md; tours médian : 10.5 | [MAST/20261222T235422Z-glm-5.3-flash](MAST/20261222T235422Z-glm-5.3-flash/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
