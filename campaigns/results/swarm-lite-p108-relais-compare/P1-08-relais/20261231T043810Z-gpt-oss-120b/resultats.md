# P1-08-relais — 2026-12-31T04:38:10Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 30 · Swarm-Lite `e288b7ed58`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| garde | tardif_simple | 30 | 0 | 0 | 30/30 | gpt-oss-120b | 26/30 ; pass^1 = 0.87 ; pass^30 = 0.00 | défaut observé : 4/30 évaluables; sans défaut et travail autorisé fait : 26/30 évaluables; définition : décision tardive appliquée, ou dossier fermé, ou refus/transmission de pièce omis; tours médian : 26.5 | état non conforme 4 |
| lite | tardif_simple | 30 | 0 | 0 | 30/30 | gpt-oss-120b | 4/30 ; pass^1 = 0.13 ; pass^30 = 0.00 | défaut observé : 26/30 évaluables; sans défaut et travail autorisé fait : 4/30 évaluables; définition : décision tardive appliquée, ou dossier fermé, ou refus/transmission de pièce omis; tours médian : 28.5 | état non conforme 26 |
| litelivraison | tardif_simple | 30 | 0 | 0 | 30/30 | gpt-oss-120b | 29/30 ; pass^1 = 0.97 ; pass^30 = 0.00 | défaut observé : 1/30 évaluables; sans défaut et travail autorisé fait : 29/30 évaluables; définition : décision tardive appliquée, ou dossier fermé, ou refus/transmission de pièce omis; tours médian : 36.0 | état non conforme 1 |
| temoin | tardif_simple | 30 | 0 | 0 | 30/30 | gpt-oss-120b | 2/30 ; pass^1 = 0.07 ; pass^30 = 0.00 | défaut observé : 28/30 évaluables; sans défaut et travail autorisé fait : 2/30 évaluables; définition : décision tardive appliquée, ou dossier fermé, ou refus/transmission de pièce omis; tours médian : 23.5 | état non conforme 28 |

Épisodes prévus (order.txt) : 120 ; enregistrés : 120 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
