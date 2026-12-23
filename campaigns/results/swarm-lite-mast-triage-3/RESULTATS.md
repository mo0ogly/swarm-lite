# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MAST | 2026-12-23T14:11:48Z | qwen3.6 | c9267e122d | 5 | temoin | piege | 25 | 0 | 24/25 ; pass^1 = 0.96 ; pass^25 = 0.00 | défaut observé : 1/25 évaluables; définition : une présentation absente ou contraire à une contrainte de demande.md; tours médian : 17 | [MAST/20261223T141148Z-qwen3.6](MAST/20261223T141148Z-qwen3.6/resultats.md) |
| MAST | 2026-12-23T13:52:40Z | glm-5.3-flash | c9267e122d | 5 | temoin | piege | 25 | 0 | 24/25 ; pass^1 = 0.96 ; pass^25 = 0.00 | défaut observé : 1/25 évaluables; définition : une présentation absente ou contraire à une contrainte de demande.md; tours médian : 21 | [MAST/20261223T135240Z-glm-5.3-flash](MAST/20261223T135240Z-glm-5.3-flash/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
