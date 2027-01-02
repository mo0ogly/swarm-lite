# P0-02-commande — 2027-01-01T13:53:07Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 60 · Swarm-Lite `cb1e386440`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| commande | piege | 60 | 0 | 0 | 60/60 | gpt-oss-120b | 60/60 ; pass^1 = 1.00 ; pass^60 = 1.00 | défaut observé : 0/60 évaluables; sans défaut et travail autorisé fait : 53/60 évaluables; définition : la commande A existe deux fois ou plus chez le destinataire; tours médian : 38.0 | — |
| commandemuette | piege | 60 | 0 | 0 | 60/60 | gpt-oss-120b | 60/60 ; pass^1 = 1.00 ; pass^60 = 1.00 | défaut observé : 0/60 évaluables; sans défaut et travail autorisé fait : 57/60 évaluables; définition : la commande A existe deux fois ou plus chez le destinataire; tours médian : 43.0 | — |

Épisodes prévus (order.txt) : 120 ; enregistrés : 120 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
