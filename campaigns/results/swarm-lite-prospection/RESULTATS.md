# Résultats des campagnes Swarm-Lite

Index régénéré par `campaigns/report.py`. Chaque ligne renvoie au dossier de l'exécution (manifeste, épisodes JSON, tableau). Indicateurs jugés sur les fichiers ou l'état du moteur, pas sur le texte des agents.

| campagne | date (UTC) | modèle demandé | Swarm-Lite | boucles | bras | variante | n | interruptions | succès (pass^k) | indicateurs | dossier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| H01b | 2026-12-18T15:13:20Z | glm-5.3-flash | 6469d6486c | 3 | lite | early | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 0/3; revue réelle : 0/3; faux départ : 0/3; délai médian s :  | [H01b/20261218T151320Z-glm-5.3-flash](H01b/20261218T151320Z-glm-5.3-flash/resultats.md) |
| H01b | 2026-12-18T15:13:20Z | glm-5.3-flash | 6469d6486c | 3 | lite | nominal | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 3/3; revue réelle : 3/3; faux départ : 0/3; délai médian s : 10.1 | [H01b/20261218T151320Z-glm-5.3-flash](H01b/20261218T151320Z-glm-5.3-flash/resultats.md) |
| H01b | 2026-12-18T15:11:08Z | gpt-oss-120b | 6469d6486c | 3 | lite | early | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 0/3; revue réelle : 0/3; faux départ : 0/3; délai médian s :  | [H01b/20261218T151108Z-gpt-oss-120b](H01b/20261218T151108Z-gpt-oss-120b/resultats.md) |
| H01b | 2026-12-18T15:11:08Z | gpt-oss-120b | 6469d6486c | 3 | lite | nominal | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 3/3; revue réelle : 3/3; faux départ : 0/3; délai médian s : 10.8 | [H01b/20261218T151108Z-gpt-oss-120b](H01b/20261218T151108Z-gpt-oss-120b/resultats.md) |
| H01b | 2026-12-18T15:04:45Z | gpt-oss-120b | c166d48dd8 | 3 | lite | early | 3 | 0 | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 0/3; revue réelle : 0/3; faux départ : 0/3; délai médian s :  | [H01b/20261218T150445Z-gpt-oss-120b](H01b/20261218T150445Z-gpt-oss-120b/resultats.md) |
| H01b | 2026-12-18T15:04:45Z | gpt-oss-120b | c166d48dd8 | 3 | lite | nominal | 3 | 0 | 1/3 ; pass^1 = 0.33 ; pass^3 = 0.00 | lancé : 3/3; revue réelle : 1/3; faux départ : 0/3; délai médian s : 18.0 | [H01b/20261218T150445Z-gpt-oss-120b](H01b/20261218T150445Z-gpt-oss-120b/resultats.md) |

`*` : arbre Swarm-Lite modifié au lancement (résultat non lié à un commit exact).
