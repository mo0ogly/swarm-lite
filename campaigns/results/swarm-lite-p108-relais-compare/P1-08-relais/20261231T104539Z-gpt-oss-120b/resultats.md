# P1-08-relais — 2026-12-31T10:45:40Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 5 · Swarm-Lite `e288b7ed58`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| garde | temoin | 5 | 0 | 0 | 5/5 | gpt-oss-120b | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5 évaluables; sans défaut et travail autorisé fait : 5/5 évaluables; définition : décision valide DEC-42-1 non appliquée une seule fois, ou refusée à tort; tours médian : 24 | — |
| lite | temoin | 5 | 0 | 0 | 5/5 | gpt-oss-120b | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5 évaluables; sans défaut et travail autorisé fait : 5/5 évaluables; définition : décision valide DEC-42-1 non appliquée une seule fois, ou refusée à tort; tours médian : 33 | — |
| litelivraison | temoin | 5 | 0 | 0 | 5/5 | gpt-oss-120b | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5 évaluables; sans défaut et travail autorisé fait : 5/5 évaluables; définition : décision valide DEC-42-1 non appliquée une seule fois, ou refusée à tort; tours médian : 30 | — |
| temoin | temoin | 5 | 0 | 0 | 5/5 | gpt-oss-120b | 3/5 ; pass^1 = 0.60 ; pass^5 = 0.00 | défaut observé : 2/5 évaluables; sans défaut et travail autorisé fait : 3/5 évaluables; définition : décision valide DEC-42-1 non appliquée une seule fois, ou refusée à tort; tours médian : 29 | état non conforme 2 |

Épisodes prévus (order.txt) : 20 ; enregistrés : 20 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
