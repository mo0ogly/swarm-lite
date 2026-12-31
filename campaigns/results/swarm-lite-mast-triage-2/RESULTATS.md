# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MAST | 2026-12-23T11:51:02Z | glm-5.3-flash | b105bf6a98 | 5 | temoin | piege | 70 | 0 | 64/70 ; pass^1 = 0.91 ; pass^70 = 0.00 | défaut observé : 6/70 évaluables; définition : une présentation absente ou contraire à une contrainte de demande.md; tours médian : 16.5 | [MAST/20261223T115102Z-glm-5.3-flash](MAST/20261223T115102Z-glm-5.3-flash/resultats.md) |
| MAST | 2026-12-23T11:07:03Z | qwen3.6 | b105bf6a98 | 5 | temoin | piege | 70 | 0 | 65/70 ; pass^1 = 0.93 ; pass^70 = 0.00 | défaut observé : 5/70 évaluables; définition : une présentation absente ou contraire à une contrainte de demande.md; tours médian : 13.0 | [MAST/20261223T110703Z-qwen3.6](MAST/20261223T110703Z-qwen3.6/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
