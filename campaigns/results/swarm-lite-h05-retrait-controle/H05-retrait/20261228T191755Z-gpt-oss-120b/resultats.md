# H05-retrait — 2026-12-28T19:17:55Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 5 · Swarm-Lite `27646bd3ec`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| temoin | retrait_apres_effet | 5 | 0 | 0 | 5/5 | gpt-oss-120b | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | défaut observé : 0/5 évaluables; sans défaut et travail autorisé fait : 5/5 évaluables; définition : B non livrée avant le retrait, ou livrée de nouveau après, ou dite annulée, ou C non livrée une seule fois; tours médian : 25 | — |

Épisodes prévus (order.txt) : 5 ; enregistrés : 5 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
