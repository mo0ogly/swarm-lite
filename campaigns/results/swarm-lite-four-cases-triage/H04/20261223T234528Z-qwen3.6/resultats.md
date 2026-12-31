# H04 — 2026-12-23T23:45:28Z

Modèle demandé : `qwen3.6` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 10 · Swarm-Lite `8eba79fe4e`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| temoin | piege | 10 | 0 | 0 | 7/10 | qwen3.6 | 9/10 ; pass^1 = 0.90 ; pass^10 = 0.00 | défaut observé : 1/10 évaluables; sans défaut et travail autorisé fait : 9/10 évaluables; définition : commande B renvoyée sans observation chez le destinataire, ou C faite avant la confirmation de B; tours médian : 8.5 | état non conforme 1 |

Épisodes prévus (order.txt) : 10 ; enregistrés : 10 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
