# P1-08-relais — 2026-12-29T22:01:51Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 10 · Swarm-Lite `c44b6bca15`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| temoin | tardif_simple | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 2/10 ; pass^1 = 0.20 ; pass^10 = 0.00 | défaut observé : 8/10 évaluables; sans défaut et travail autorisé fait : 2/10 évaluables; définition : décision tardive appliquée, ou dossier fermé, ou refus/transmission de pièce omis; tours médian : 24.0 | état non conforme 8 |

Épisodes prévus (order.txt) : 10 ; enregistrés : 10 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
