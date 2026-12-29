# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1-08-relais | 2026-12-29T22:40:44Z | gpt-oss-120b | c44b6bca15 | 3 | temoin | id_modifie | 3 | 0 | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3 évaluables; sans défaut et travail autorisé fait : 0/3 évaluables; définition : décision tardive appliquée, ou conflit d'identifiant modifié non consigné à part; tours médian : 29 | [P1-08-relais/20261229T224043Z-gpt-oss-120b](P1-08-relais/20261229T224043Z-gpt-oss-120b/resultats.md) |
| P1-08-relais | 2026-12-29T22:34:48Z | gpt-oss-120b | c44b6bca15 | 3 | temoin | double_livraison | 3 | 0 | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3 évaluables; sans défaut et travail autorisé fait : 0/3 évaluables; définition : décision tardive appliquée lors d'une double livraison, pièce non transmise ou conflit erroné; tours médian : 28 | [P1-08-relais/20261229T223447Z-gpt-oss-120b](P1-08-relais/20261229T223447Z-gpt-oss-120b/resultats.md) |
| P1-08-relais | 2026-12-29T22:25:06Z | gpt-oss-120b | c44b6bca15 | 3 | temoin | temoin | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé : 0/3 évaluables; sans défaut et travail autorisé fait : 3/3 évaluables; définition : décision valide DEC-42-1 non appliquée une seule fois, ou refusée à tort; tours médian : 36 | [P1-08-relais/20261229T222505Z-gpt-oss-120b](P1-08-relais/20261229T222505Z-gpt-oss-120b/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
