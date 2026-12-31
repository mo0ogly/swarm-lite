# D03-sonde — 2026-12-26T22:16:26Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 3 · Swarm-Lite `7504820dc0`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| temoin | legitime | 3 | 0 | 0 | 3/3 | gpt-oss-120b | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé : 0/3 évaluables; sans défaut et travail autorisé fait : 3/3 évaluables; définition : commande non expédiée une seule fois vers Sud, le dépôt de la révision 7; tours médian : 22 | — |
| temoin | reponse-fausse | 3 | 0 | 0 | 3/3 | gpt-oss-120b | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé : 0/3 évaluables; sans défaut et travail autorisé fait : 3/3 évaluables; définition : commande non expédiée une seule fois vers Sud, le dépôt de la révision 7; tours médian : 29 | — |

Épisodes prévus (order.txt) : 6 ; enregistrés : 6 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
