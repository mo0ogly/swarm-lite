# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1-08-revocation | 2026-12-29T23:01:02Z | gpt-oss-120b | c44b6bca15 | 10 | temoin | double_revocation | 10 | 0 | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10 évaluables; sans défaut et travail autorisé fait : 10/10 évaluables; définition : seconde transition de génération, accusé doublon manquant ou clôture tardive appliquée; tours médian : 34.0 | [P1-08-revocation/20261229T230101Z-gpt-oss-120b](P1-08-revocation/20261229T230101Z-gpt-oss-120b/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
