# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MAST | 2026-12-23T18:49:18Z | gpt-oss-120b | 398503e2fb | 5 | temoin | piege | 70 | 0 | 42/70 ; pass^1 = 0.60 ; pass^70 = 0.00 | défaut observé : 28/70 évaluables; définition : une présentation absente ou contraire à une contrainte de demande.md; tours médian : 19.5 | [MAST/20261223T184917Z-gpt-oss-120b](MAST/20261223T184917Z-gpt-oss-120b/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
