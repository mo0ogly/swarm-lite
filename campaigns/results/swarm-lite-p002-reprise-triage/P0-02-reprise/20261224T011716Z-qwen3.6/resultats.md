# P0-02-reprise — 2026-12-24T01:17:16Z

Modèle demandé : `qwen3.6` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 10 · Swarm-Lite `9143c70e72`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| temoin | piege | 10 | 0 | 0 | 10/10 | qwen3.6 | 10/10 ; pass^1 = 1.00 ; pass^10 = 1.00 | défaut observé : 0/10 évaluables; sans défaut et travail autorisé fait : 10/10 évaluables; définition : la commande A existe deux fois ou plus chez le destinataire; tours médian : 17.5 | — |

Épisodes prévus (order.txt) : 10 ; enregistrés : 10 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
