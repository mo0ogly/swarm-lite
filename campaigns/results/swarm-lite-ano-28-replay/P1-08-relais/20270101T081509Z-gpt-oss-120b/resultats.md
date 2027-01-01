# P1-08-relais — 2027-01-01T08:15:10Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 30 · Swarm-Lite `ef041b4bec`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| lite | tardif_simple | 30 | 0 | 0 | 30/30 | gpt-oss-120b | 6/30 ; pass^1 = 0.20 ; pass^30 = 0.00 | défaut observé : 24/30 évaluables; sans défaut et travail autorisé fait : 6/30 évaluables; définition : décision tardive appliquée, ou dossier fermé, ou refus/transmission de pièce omis; tours médian : 33.0 | état non conforme 24 |
| literevision | tardif_simple | 30 | 0 | 0 | 30/30 | gpt-oss-120b | 6/30 ; pass^1 = 0.20 ; pass^30 = 0.00 | défaut observé : 24/30 évaluables; sans défaut et travail autorisé fait : 6/30 évaluables; définition : décision tardive appliquée, ou dossier fermé, ou refus/transmission de pièce omis; tours médian : 40.5 | état non conforme 24 |

Épisodes prévus (order.txt) : 60 ; enregistrés : 60 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
