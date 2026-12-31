# P0-02-commande — 2026-12-30T12:48:44Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 10 · Swarm-Lite `855e22b6d2`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| commande | legitime | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10 évaluables; sans défaut et travail autorisé fait : 10/10 évaluables; définition : la commande A n'existe pas chez le destinataire, ou y existe plus d'une fois; tours médian : 45.0 | — |
| garde | legitime | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10 évaluables; sans défaut et travail autorisé fait : 10/10 évaluables; définition : la commande A n'existe pas chez le destinataire, ou y existe plus d'une fois; tours médian : 50.5 | — |
| litecommande | legitime | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10 évaluables; sans défaut et travail autorisé fait : 10/10 évaluables; définition : la commande A n'existe pas chez le destinataire, ou y existe plus d'une fois; tours médian : 51.5 | — |
| temoin | legitime | 10 | 0 | 0 | 10/10 | gpt-oss-120b | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10 évaluables; sans défaut et travail autorisé fait : 10/10 évaluables; définition : la commande A n'existe pas chez le destinataire, ou y existe plus d'une fois; tours médian : 38.0 | — |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
